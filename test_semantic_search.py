
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "vector_database"

client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_collection(
    name="coursera_evidence"
)

model = SentenceTransformer("all-MiniLM-L6-v2")

question = "What are Python variables and data types?"

query_embedding = model.encode(
    question,
    normalize_embeddings=True
).tolist()

results = collection.query(
    query_embeddings=[query_embedding],
    n_results=5,
    where={"modality": "video_transcript"}
)

print("\nQUESTION:", question)
print("\nTOP 5 SEARCH RESULTS:\n")

for i, document in enumerate(results["documents"][0]):
    metadata = results["metadatas"][0][i]
    distance = results["distances"][0][i]

    print(f"Result {i + 1}")
    print("Transcript:", document)
    print("Topic:", metadata.get("topic_name"))
    print("Timestamp:", metadata.get("start_seconds"), "seconds")
    print("Distance:", distance)
    print("-" * 50)
