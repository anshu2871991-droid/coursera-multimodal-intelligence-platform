
import argparse
import sqlite3
import subprocess
import sys
from pathlib import Path

from backend.asset_registry import DB_PATH, update_job_status


BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_FILE = (
    "Learn Python in Less than 10 Minutes for Beginners "
    "(Fast & Easy) (1).mp4"
)


def get_job_details(job_id):
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            """
            SELECT
                j.job_id,
                j.status,
                a.asset_id,
                a.file_name,
                a.file_path,
                a.file_type,
                a.file_extension
            FROM processing_jobs j
            JOIN assets a ON a.asset_id = j.asset_id
            WHERE j.job_id = ?
            """,
            (job_id,)
        ).fetchone()

    return dict(row) if row else None


def run_pipeline(script_path):
    script = BASE_DIR / script_path

    if not script.is_file():
        raise FileNotFoundError(
            f"Pipeline script not found: {script}"
        )

    print(f"\nRunning: {script_path}")

    subprocess.run(
        [sys.executable, str(script)],
        cwd=BASE_DIR,
        check=True
    )

    print(f"Completed: {script_path}")


def get_pipeline_steps(asset):
    file_name = asset["file_name"]
    file_type = asset["file_type"]

    # PDF workflow
    if file_type == "pdf":
        return [
            "pipelines/ingest_documents.py",
            "ai/index_documents.py"
        ]

    # Video workflow
    if file_type == "video":
        return [
            "pipelines/extract_video_frames.py",
            "pipelines/transcribe_video.py",
            "pipelines/map_transcript_topics.py",
            "pipelines/analyze_video_frames.py",
            "pipelines/map_video_frames.py",
            "ai/index_transcripts.py",
            "ai/index_visual_analysis.py"
        ]

    # Coordinated learning analytics workflow.
    # Run this only from the primary quiz response job.
    if (
        file_type == "dataset"
        and file_name == "quiz_responses.csv"
    ):
        required_files = [
            "quiz_responses.csv",
            "student_comments.csv",
            "video_topics.csv"
        ]

        missing = [
            name
            for name in required_files
            if not (BASE_DIR / "data" / "raw" / name).is_file()
        ]

        if missing:
            raise FileNotFoundError(
                "Required learning datasets missing: "
                + ", ".join(missing)
            )

        return [
            "pipelines/analyze_learning.py",
            "ai/build_evidence_index.py"
        ]

    raise ValueError(
        f"No independent workflow configured for {file_name}. "
        "This asset is a supporting dataset or generated file."
    )


def process_job(job_id, force=False):
    asset = get_job_details(job_id)

    if asset is None:
        raise ValueError(f"Job not found: {job_id}")

    if asset["status"] == "completed" and not force:
        print("Job already completed. Use --force to rerun.")
        return False

    if asset["status"] == "processing" and not force:
        print(
            "Job is already processing. "
            "Check that another process is not running it."
        )
        return False

    print("\nAUTOMATIC ASSET PROCESSING")
    print("=" * 55)
    print("File:", asset["file_name"])
    print("Type:", asset["file_type"])
    print("Job ID:", job_id)

    try:
        steps = get_pipeline_steps(asset)

        update_job_status(job_id, "processing")

        for step in steps:
            run_pipeline(step)

        update_job_status(
            job_id,
            "completed",
            error_message=None
        )

        print("\nPROCESSING COMPLETED")
        print("File:", asset["file_name"])

        return True

    except Exception as error:
        update_job_status(
            job_id,
            "failed",
            error_message=str(error)
        )

        print("\nPROCESSING FAILED")
        print("Reason:", error)

        return False


def main():
    parser = argparse.ArgumentParser(
        description="Coursera asset processing service"
    )

    parser.add_argument("--job-id")
    parser.add_argument("--pending", action="store_true")
    parser.add_argument("--force", action="store_true")

    args = parser.parse_args()

    if args.job_id:
        process_job(args.job_id, force=args.force)

    elif args.pending:
        with sqlite3.connect(DB_PATH) as connection:
            rows = connection.execute(
                """
                SELECT job_id
                FROM processing_jobs
                WHERE status = 'pending'
                ORDER BY created_at
                """
            ).fetchall()

        print("Pending jobs:", len(rows))

        for row in rows:
            process_job(row[0])

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
