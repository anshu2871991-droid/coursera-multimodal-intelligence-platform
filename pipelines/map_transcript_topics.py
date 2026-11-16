
import json
from pathlib import Path

import pandas as pd


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "transcripts"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TRANSCRIPT_PATH = (
    RAW_DIR / "transcripts" / "video_transcript.json"
)

TOPIC_PATH = RAW_DIR / "video_topics.csv"

OUTPUT_PATH = OUTPUT_DIR / "mapped_transcript.csv"


# ==================================================
# 2. VALIDATE INPUT FILES
# ==================================================

if not TRANSCRIPT_PATH.exists():
    raise FileNotFoundError(
        f"Transcript file not found: {TRANSCRIPT_PATH}"
    )

if not TOPIC_PATH.exists():
    raise FileNotFoundError(
        f"Topic metadata file not found: {TOPIC_PATH}"
    )


# ==================================================
# 3. LOAD TRANSCRIPT AND TOPIC DATA
# ==================================================

with open(
    TRANSCRIPT_PATH,
    "r",
    encoding="utf-8"
) as file:
    transcript = json.load(file)

topics = pd.read_csv(TOPIC_PATH)

if not transcript:
    raise ValueError("Transcript file is empty.")

if topics.empty:
    raise ValueError("Topic metadata file is empty.")


# ==================================================
# 4. CONVERT HH:MM:SS INTO SECONDS
# ==================================================

def to_seconds(time_text):

    parts = str(time_text).strip().split(":")

    if len(parts) != 3:
        raise ValueError(
            f"Invalid timestamp format: {time_text}"
        )

    hours, minutes, seconds = map(int, parts)

    return (
        hours * 3600
        + minutes * 60
        + seconds
    )


topics["start_seconds"] = (
    topics["approx_start_time"].apply(to_seconds)
)

topics["end_seconds"] = (
    topics["approx_end_time"].apply(to_seconds)
)

if (topics["end_seconds"] <= topics["start_seconds"]).any():
    raise ValueError("Invalid topic time range detected.")


# ==================================================
# 5. MAP EACH TRANSCRIPT TO ONE BEST-FIT TOPIC
# ==================================================

mapped_segments = []
unmatched_segments = []

for segment in transcript:

    segment_start = float(segment["start_seconds"])
    segment_end = float(segment["end_seconds"])

    if segment_end <= segment_start:
        unmatched_segments.append(segment["segment_id"])
        continue

    matching_topics = topics[
        topics["video_id"] == segment["video_id"]
    ].copy()

    if matching_topics.empty:
        unmatched_segments.append(segment["segment_id"])
        continue

    # Calculate actual overlap duration
    matching_topics["overlap_seconds"] = (
        matching_topics["end_seconds"].clip(
            upper=segment_end
        )
        -
        matching_topics["start_seconds"].clip(
            lower=segment_start
        )
    ).clip(lower=0)

    # Keep only topics with positive overlap
    matching_topics = matching_topics[
        matching_topics["overlap_seconds"] > 0
    ]

    if matching_topics.empty:
        unmatched_segments.append(segment["segment_id"])
        continue

    # Select the topic with the greatest overlap.
    # If tied, prefer the narrower topic time range.
    matching_topics["topic_duration"] = (
        matching_topics["end_seconds"]
        - matching_topics["start_seconds"]
    )

    matching_topics = matching_topics.sort_values(
        by=["overlap_seconds", "topic_duration"],
        ascending=[False, True],
        kind="stable"
    )

    best_topic = matching_topics.iloc[0]

    mapped_segments.append({
        "segment_id": segment["segment_id"],
        "course_id": best_topic["course_id"],
        "video_id": segment["video_id"],
        "topic_id": best_topic["topic_id"],
        "topic_name": best_topic["topic_name"],
        "start_seconds": segment_start,
        "end_seconds": segment_end,
        "text": segment["text"],
        "source_video": segment["source_video"],
        "mapping_method": "maximum_time_overlap",
        "overlap_seconds": float(
            best_topic["overlap_seconds"]
        )
    })


# ==================================================
# 6. SAVE MAPPED TRANSCRIPT DATA
# ==================================================

mapped_df = pd.DataFrame(mapped_segments)

if mapped_df.empty:
    raise ValueError(
        "No transcript segments could be mapped."
    )

mapped_df.to_csv(
    OUTPUT_PATH,
    index=False
)


# ==================================================
# 7. DISPLAY MAPPING RESULTS
# ==================================================

print("\nTRANSCRIPT TOPIC MAPPING COMPLETE")
print("=" * 55)

print("Original transcript segments:", len(transcript))

print("Mapped segments:", len(mapped_df))

print("Unique mapped segments:", mapped_df["segment_id"].nunique())

print("Unmatched segments:", len(unmatched_segments))

print("\nTOPIC DISTRIBUTION")

print(
    mapped_df["topic_name"]
    .value_counts()
    .to_string()
)

print("\nT0019-T0021 MAPPING CHECK")

print(
    mapped_df[
        mapped_df["segment_id"].isin([
            "PY101_V01_T0019",
            "PY101_V01_T0020",
            "PY101_V01_T0021"
        ])
    ][
        [
            "segment_id",
            "topic_id",
            "topic_name",
            "overlap_seconds",
            "text"
        ]
    ].to_string(index=False)
)

print("\nSAVED FILE:")
print(OUTPUT_PATH)

print("\nMAPPING PROCESS COMPLETED")
