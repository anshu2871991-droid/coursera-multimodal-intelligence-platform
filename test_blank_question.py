from ai.rag_pipeline import retrieve_evidence

print("BLANK QUESTION VALIDATION TEST")

test_questions = ["", "   ", "\t"]

for question in test_questions:
    try:
        retrieve_evidence(
            question=question,
            topic_id="for_loop"
        )

        print(f"FAIL: Accepted question: {question!r}")

    except ValueError as error:
        print(f"PASS: Rejected {question!r} - {error}")

print("TEST COMPLETED")