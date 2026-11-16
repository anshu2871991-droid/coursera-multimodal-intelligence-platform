from ai.rag_pipeline import retrieve_evidence

print("TOP_K VALIDATION TEST")

test_values = [0, -1, "3", True]

for value in test_values:
    try:
        retrieve_evidence(
            question="Explain Python loops",
            topic_id="for_loop",
            top_k=value
        )

        print(f"FAIL: Accepted invalid top_k value: {value!r}")

    except ValueError as error:
        print(f"PASS: Rejected {value!r} - {error}")

print("\nTEST COMPLETED")