
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "vector_database"

client = chromadb.PersistentClient(path=str(DB_DIR))

print("Database path:", DB_DIR)

collections = client.list_collections()

print("\nAvailable collections:")

for collection in collections:
    print("Collection:", collection.name)
    print("Records:", collection.count())
