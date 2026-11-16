
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "vector_database"

client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(name="coursera_evidence")

# Get one existing transcript topic ID
sample = collection.get(
    where={"modality": "video_transcript"},
    include=["metadatas"],
    limit=1
)

if not sample["metadatas"]:
    raise ValueError("No transcript records found.")

topic_id = sample["metadatas"][0]["topic_id"]

# Retrieve records belonging to this topic only
results = collection.get(
    where={
        "$and": [
            {"modality": "video_transcript"},
            {"topic_id": topic_id}
        ]
    },
    include=["metadatas"]
)

print("TOPIC FILTERING TEST")
print("-" * 40)
print("Selected topic ID:", topic_id)
print("Retrieved records:", len(results["ids"]))

wrong_records = [
    metadata for metadata in results["metadatas"]
    if metadata.get("topic_id") != topic_id
    or metadata.get("modality") != "video_transcript"
]

print("Incorrectly filtered records:", len(wrong_records))

if results["ids"] and not wrong_records:
    print("TEST RESULT: PASS")
else:
    print("TEST RESULT: FAIL")
