
import json
from pathlib import Path

import chromadb
import pandas as pd
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

VIDEO_ANALYSIS_FILE = (
    PROCESSED_DIR / "video_analysis" / "video_frame_analysis.json"
)

FRAME_MAPPING_FILE = (
    PROCESSED_DIR / "video_frames" / "frame_topic_mapping.csv"
)

DB_DIR = BASE_DIR / "vector_database"

COLLECTION_NAME = "coursera_evidence"

# --------------------------------------------------
# 2. INITIALIZE EMBEDDING MODEL
# --------------------------------------------------

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# --------------------------------------------------
# 3. CONNECT TO CHROMADB
# --------------------------------------------------

client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

# --------------------------------------------------
# 4. PREPARE EVIDENCE
# --------------------------------------------------

ids = []
documents = []
metadatas = []

def add_evidence(evidence_id, text, metadata):

    if not isinstance(text, str) or not text.strip():
        return

    ids.append(str(evidence_id))
    documents.append(text.strip())

    # Shared internal evidence is available to educators
    metadata["access_level"] = "internal"

    metadatas.append(metadata)


# --------------------------------------------------
# 5. INDEX STUDENT COMMENTS
# --------------------------------------------------

comments_file = RAW_DIR / "student_comments.csv"

if comments_file.exists():

    comments = pd.read_csv(comments_file)

    for _, row in comments.iterrows():

        add_evidence(
            evidence_id=f"comment_{row['comment_id']}",

            text=str(row["comment_text"]),

            metadata={
                "modality": "learner_comment",
                "source_id": str(row["comment_id"]),
                "course_id": str(row["course_id"]),
                "video_id": str(row["video_id"]),
                "topic_id": str(row["topic_id"]),
                "source_location": "student_comments.csv"
            }
        )

    print("Student comments loaded:", len(comments))

else:
    print("WARNING: student_comments.csv not found")


# --------------------------------------------------
# 6. INDEX QUIZ ANALYTICS
# --------------------------------------------------

learning_file = PROCESSED_DIR / "learning_difficulty_summary.csv"

if learning_file.exists():

    learning = pd.read_csv(learning_file)

    for _, row in learning.iterrows():

        text = (
            f"Topic: {row['topic_name']}. "
            f"Quiz attempts: {row['total_attempts']}. "
            f"Incorrect answers: {row['incorrect_answers']}. "
            f"Incorrect rate: {row['incorrect_rate_pct']} percent. "
            f"Student comment count: {row['comment_count']}."
        )

        add_evidence(
            evidence_id=(
                f"analytics_{row['course_id']}_"
                f"{row['video_id']}_{row['topic_id']}"
            ),

            text=text,

            metadata={
                "modality": "quiz_analytics",
                "source_id": str(row["topic_id"]),
                "course_id": str(row["course_id"]),
                "video_id": str(row["video_id"]),
                "topic_id": str(row["topic_id"]),
                "source_location": "learning_difficulty_summary.csv"
            }
        )

    print("Quiz analytics loaded:", len(learning))

else:
    print("WARNING: learning_difficulty_summary.csv not found")


# --------------------------------------------------
# 7. INDEX VIDEO FRAME DESCRIPTIONS
# --------------------------------------------------

if VIDEO_ANALYSIS_FILE.exists() and FRAME_MAPPING_FILE.exists():

    with open(VIDEO_ANALYSIS_FILE, "r", encoding="utf-8") as file:
        frame_descriptions = json.load(file)

    frame_mapping = pd.read_csv(FRAME_MAPPING_FILE)

    # Match descriptions and mappings using frame filename
    for frame in frame_descriptions:

        if frame.get("analysis_status") != "completed":
            continue

        description = frame.get("description", "")

        source_file = frame.get("source_file", "")

        if not description or not source_file:
            continue

        frame_name = Path(source_file).name

        matching_rows = frame_mapping[
            frame_mapping["frame_file"].astype(str) == frame_name
        ]

        if matching_rows.empty:
            print("No topic mapping found for:", frame_name)
            continue

        for _, mapping in matching_rows.iterrows():

            topic_id = mapping["topic_id"]

            if pd.isna(topic_id):
                topic_id = "unassigned"
            else:
                topic_id = str(topic_id)

            mapping_status = str(mapping["mapping_status"])

            timestamp = int(mapping["timestamp_seconds"])

            video_id = str(frame.get("video_id", "unknown"))

            evidence_id = (
                f"frame_{video_id}_{timestamp}_{topic_id}"
            )

            add_evidence(
                evidence_id=evidence_id,

                text=description,

                metadata={
                    "modality": "video_visual_analysis",
                    "source_id": frame_name,
                    "course_id": str(frame.get("course_id", "PY101")),
                    "video_id": video_id,
                    "topic_id": topic_id,
                    "timestamp_seconds": timestamp,
                    "start_seconds": timestamp,
                    "end_seconds": timestamp,
                    "timestamp_status": "candidate_image_match",
                    "topic_mapping_status": mapping_status,
                    "source_location": source_file,
                    "source_file": source_file,
                    "model": str(frame.get("model", "unknown"))
                }
            )

    print("Video frame descriptions loaded:", len(frame_descriptions))

else:
    print("WARNING: Video analysis or frame mapping file not found")


# --------------------------------------------------
# 8. GENERATE EMBEDDINGS
# --------------------------------------------------

print("\nTotal evidence records prepared:", len(documents))

if not documents:
    raise RuntimeError("No evidence available to index.")

print("Generating embeddings...")

embeddings = model.encode(
    documents,
    normalize_embeddings=True,
    show_progress_bar=True
).tolist()


# --------------------------------------------------
# 9. STORE IN CHROMADB
# --------------------------------------------------

print("Saving evidence into ChromaDB...")

collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas
)

print("\n-----------------------------------")
print("EVIDENCE INDEXING COMPLETED")
print("-----------------------------------")

print("Newly prepared records:", len(ids))
print("Total collection records:", collection.count())
print("Database location:", DB_DIR)
