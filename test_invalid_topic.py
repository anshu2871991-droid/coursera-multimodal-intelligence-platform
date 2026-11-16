
from ai.rag_pipeline import retrieve_evidence

print("INVALID TOPIC EVIDENCE ANALYSIS")
print("-" * 50)

evidence = retrieve_evidence(
    question="Explain Python loops",
    topic_id="invalid_topic_123"
)

print("Total evidence returned:", len(evidence))

for item in evidence:
    print("\nReference:", item["reference"])
    print("Modality:", item["modality"])
    print("Topic ID:", item["topic_id"])
    print("Source:", item["source_location"])
    print("Text:", item["text"][:200])

print("\nANALYSIS COMPLETE")
