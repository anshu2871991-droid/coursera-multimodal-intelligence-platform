
from ai.rag_pipeline import retrieve_evidence

print("EMPTY QUESTION VALIDATION TEST")
print("-" * 40)

try:
    retrieve_evidence(
        question="",
        topic_id="for_loop"
    )

    print("TEST RESULT: FAIL")
    print("Empty question was accepted.")

except ValueError as error:
    print("Error received:", error)
    print("TEST RESULT: PASS")

