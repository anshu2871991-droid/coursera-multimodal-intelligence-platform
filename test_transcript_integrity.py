
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "vector_database"

client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(name="coursera_evidence")

records = collection.get(
    where={"modality": "video_transcript"},
    include=["metadatas"]
)

ids = records["ids"]
metadatas = records["metadatas"]

duplicate_count = len(ids) - len(set(ids))

missing_topic = sum(
    1 for metadata in metadatas
    if not metadata.get("topic_id")
)

print("TRANSCRIPT DATABASE INTEGRITY TEST")
print("-----------------------------------")
print("Total transcript records:", len(ids))
print("Unique transcript IDs:", len(set(ids)))
print("Duplicate IDs:", duplicate_count)
print("Records missing topic ID:", missing_topic)

if duplicate_count == 0 and missing_topic == 0:
    print("TEST RESULT: PASS")
else:
    print("TEST RESULT: FAIL")
