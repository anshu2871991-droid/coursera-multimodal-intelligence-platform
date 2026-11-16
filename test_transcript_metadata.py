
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

required_fields = [
    "source_id",
    "course_id",
    "video_id",
    "topic_id",
    "topic_name",
    "start_seconds",
    "end_seconds",
    "source_location",
    "mapping_method"
]

print("TRANSCRIPT METADATA TEST")
print("-" * 40)

failed_records = 0

for record_id, metadata in zip(
    records["ids"], records["metadatas"]
):
    missing = [
        field for field in required_fields
        if field not in metadata or metadata[field] is None
        or str(metadata[field]).strip() == ""
    ]

    if missing:
        failed_records += 1
        print(record_id, "Missing:", missing)

print("Total records:", len(records["ids"]))
print("Records with missing metadata:", failed_records)

if failed_records == 0:
    print("TEST RESULT: PASS")
else:
    print("TEST RESULT: FAIL")
