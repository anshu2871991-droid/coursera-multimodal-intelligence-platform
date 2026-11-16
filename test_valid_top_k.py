from ai.rag_pipeline import retrieve_evidence

print("VALID TOP_K RETRIEVAL ANALYSIS")
print("-" * 50)

evidence = retrieve_evidence(
    question="What is a Python for loop?",
    topic_id="for_loop",
    top_k=3
)

print("Requested top_k: 3")
print("Evidence returned:", len(evidence))

for item in evidence:
    print("\nReference:", item["reference"])
    print("Modality:", item["modality"])
    print("Topic ID:", item["topic_id"])
    print("Source:", item["source_location"])
    print("Text:", item["text"][:300])

print("\nANALYSIS COMPLETED")
