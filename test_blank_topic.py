from ai.rag_pipeline import retrieve_evidence

print("BLANK AND WHITESPACE TOPIC VALIDATION TEST")

test_topics = ["", "   ", "\t"]

for topic in test_topics:
    try:
        retrieve_evidence(
            question="Explain Python loops",
            topic_id=topic
        )
        print(f"FAIL: Accepted topic ID: {topic!r}")

    except ValueError as error:
        print(f"PASS: Rejected {topic!r} - {error}")

print("TEST COMPLETED")
