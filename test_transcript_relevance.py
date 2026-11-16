
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_DIR = BASE_DIR / "vector_database"

print("TRANSCRIPT RELEVANCE ANALYSIS")
print("-" * 55)

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_collection(
    name="coursera_evidence"
)

question = "Explain Python for loops and how range works"

query_embedding = model.encode(
    question,
    normalize_embeddings=True
).tolist()

results = collection.query(
    query_embeddings=[query_embedding],
    n_results=10,
    where={
        "$and": [
            {"modality": "video_transcript"},
            {"topic_id": "for_loop"}
        ]
    },
    include=[
        "documents",
        "metadatas",
        "distances"
    ]
)

for i, record_id in enumerate(results["ids"][0]):

    print(f"\nRank: {i + 1}")
    print("Record ID:", record_id)

    print(
        "Distance:",
        round(results["distances"][0][i], 4)
    )

    print(
        "Timestamp:",
        results["metadatas"][0][i].get("start_seconds")
    )

    print(
        "Transcript:",
        results["documents"][0][i]
    )

print("\nANALYSIS COMPLETED")
