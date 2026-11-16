
from ai.rag_pipeline import retrieve_evidence

print("GLOBAL TOP_K LIMIT TEST")
print("-" * 45)

for k in [1, 2, 3, 5]:

    evidence = retrieve_evidence(
        question="Explain Python for loops and range",
        topic_id="for_loop",
        top_k=k
    )

    count = len(evidence)

    print(
        f"Requested: {k} | "
        f"Returned: {count} | "
        f"{'PASS' if count <= k else 'FAIL'}"
    )

print("\nTEST COMPLETED")

