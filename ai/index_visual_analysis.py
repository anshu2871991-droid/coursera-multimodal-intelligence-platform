
import json
import hashlib
import csv
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR / "data" / "processed"
    / "video_analysis" / "video_frame_analysis.json"
)

MAPPING_PATH = (
    BASE_DIR / "data" / "processed"
    / "video_frames" / "frame_topic_mapping.csv"
)

DATABASE_PATH = BASE_DIR / "vector_database"
COLLECTION_NAME = "coursera_evidence"

MODALITY = "video_visual_analysis"
ID_PREFIX = "visual_analysis_"


# ==================================================
# 2. LOAD SOURCE DATA
# ==================================================

def load_visual_analysis():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Missing file: {INPUT_PATH}")

    with INPUT_PATH.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Visual analysis JSON must contain a list.")

    return records


def load_frame_mapping():

    if not MAPPING_PATH.exists():
        raise FileNotFoundError(f"Missing file: {MAPPING_PATH}")

    with MAPPING_PATH.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))


# ==================================================
# 3. RESOLVE TOPIC MAPPING
# ==================================================

def resolve_topic(filename, mapping_rows):

    matches = [
        row for row in mapping_rows
        if row.get("frame_file") == filename
    ]

    if not matches:
        return "unassigned", "unmatched"

    valid = [
        row for row in matches
        if row.get("mapping_status") != "unmatched"
        and row.get("topic_id", "").strip()
    ]

    if not valid:
        return "unassigned", "unmatched"

    # The 460-second frame visibly demonstrates
    # a function definition: def say_hello(name).
    if filename == "PY101_V01_frame_00460.jpg":
        functions = [
            row for row in valid
            if row.get("topic_id") == "functions"
        ]

        if functions:
            return "functions", "approximate"

    # Do not guess when multiple topic mappings remain.
    distinct_topics = {
        row["topic_id"] for row in valid
    }

    if len(distinct_topics) != 1:
        print("Ambiguous topic mapping:", filename)
        return "unassigned", "ambiguous"

    selected = valid[0]

    return (
        selected["topic_id"],
        selected.get("mapping_status", "mapped")
    )


# ==================================================
# 4. PREPARE CHROMADB RECORDS
# ==================================================

def prepare_records(records, mapping_rows):

    ids = []
    documents = []
    metadatas = []

    seen_sources = set()

    for record in records:

        if record.get("analysis_status") != "completed":
            continue

        description = str(
            record.get("description") or ""
        ).strip()

        source_file = str(
            record.get("source_file") or ""
        ).strip()

        if not description or not source_file:
            continue

        filename = Path(source_file).name

        if filename in seen_sources:
            print("Skipping duplicate:", filename)
            continue

        seen_sources.add(filename)

        digest = hashlib.sha256(
            source_file.encode("utf-8")
        ).hexdigest()[:24]

        record_id = f"{ID_PREFIX}{digest}"

        topic_id, mapping_status = resolve_topic(
            filename, mapping_rows
        )

        matching_rows = [
            row for row in mapping_rows
            if row.get("frame_file") == filename
            and row.get("timestamp_seconds", "").strip()
        ]

        timestamp = record.get("timestamp_seconds")

        if timestamp is None and matching_rows:
            timestamp = float(
                matching_rows[0]["timestamp_seconds"]
            )
        elif timestamp is not None:
            timestamp = float(timestamp)

        metadata = {
            "modality": MODALITY,
            "course_id": str(record.get("course_id", "PY101")),
            "video_id": str(record.get("video_id", "PY101_V01")),
            "topic_id": topic_id,
            "mapping_status": mapping_status,
            "source_id": filename,
            "source_file": source_file,
            "source_location": filename,
            "source_type": "video_frame",
            "analysis_model": str(record.get("model", "unknown")),
            "provenance": "gemini_visual_analysis"
        }

        if timestamp is not None:
            metadata["timestamp_seconds"] = float(timestamp)
            metadata["start_seconds"] = float(timestamp)

        ids.append(record_id)
        documents.append(description)
        metadatas.append(metadata)

    return ids, documents, metadatas


# ==================================================
# 5. INDEX INTO CHROMADB
# ==================================================

def index_visual_evidence():

    print("\nVIDEO VISUAL EVIDENCE INDEXING")
    print("=" * 55)

    records = load_visual_analysis()
    mapping_rows = load_frame_mapping()

    ids, documents, metadatas = prepare_records(
        records, mapping_rows
    )

    print("Source descriptions:", len(records))
    print("Valid descriptions:", len(ids))

    if not ids:
        print("No valid records. Database unchanged.")
        return

    print("\nLoading embedding model...")

    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Generating embeddings...")

    embeddings = model.encode(
        documents,
        show_progress_bar=True
    ).tolist()

    client = chromadb.PersistentClient(
        path=str(DATABASE_PATH)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    before_count = collection.count()

    # Stable IDs update existing records.
    # No unrelated records are deleted.
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    after_count = collection.count()

    print("\nINDEXING COMPLETE")
    print("=" * 55)
    print("Records before:", before_count)
    print("Records after:", after_count)
    print("Visual descriptions updated:", len(ids))

    # ==================================================
    # 6. VERIFY SAVED RECORDS
    # ==================================================

    saved = collection.get(
        ids=ids,
        include=["metadatas", "documents"]
    )

    print("\nFINAL METADATA VERIFICATION")
    print("=" * 55)

    for metadata in saved["metadatas"]:

        print(
            metadata["source_id"],
            "| timestamp:", metadata.get("timestamp_seconds"),
            "| topic:", metadata["topic_id"],
            "| mapping:", metadata["mapping_status"]
        )

    if len(saved["ids"]) != len(ids):
        raise RuntimeError("Verification failed: record count mismatch.")

    if before_count != after_count:
        raise RuntimeError(
            "Unexpected ChromaDB count change. Check database."
        )

    print("\nVERIFICATION PASSED")


# ==================================================
# 7. RUN
# ==================================================

if __name__ == "__main__":
    index_visual_evidence()
