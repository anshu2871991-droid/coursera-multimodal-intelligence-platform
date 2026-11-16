
import csv
import hashlib
import json
import sqlite3
import uuid

from datetime import datetime, timezone
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"

DB_PATH = BASE_DIR / "data" / "asset_registry.db"

COURSE_ASSETS_PATH = RAW_DIR / "course_assets.csv"


# --------------------------------------------------
# 2. SUPPORTED FILE TYPES
# --------------------------------------------------

SUPPORTED_TYPES = {
    ".mp4": "video",
    ".avi": "video",
    ".mov": "video",
    ".pdf": "pdf",
    ".pptx": "powerpoint",
    ".ppt": "powerpoint",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".webp": "image",
    ".csv": "dataset",
    ".json": "transcript_or_metadata",
    ".txt": "text"
}


# --------------------------------------------------
# 3. DATABASE INITIALIZATION
# --------------------------------------------------

def initialize_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS assets (
                asset_id TEXT PRIMARY KEY,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_extension TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                checksum TEXT NOT NULL UNIQUE,
                course_id TEXT,
                owner_id TEXT,
                access_level TEXT NOT NULL DEFAULT 'internal',
                source_metadata TEXT,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS processing_jobs (
                job_id TEXT PRIMARY KEY,
                asset_id TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK(status IN (
                        'pending',
                        'processing',
                        'completed',
                        'failed'
                    )),
                error_message TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                FOREIGN KEY(asset_id)
                REFERENCES assets(asset_id)
            )
        """)


# --------------------------------------------------
# 4. GENERATE FILE CHECKSUM
# --------------------------------------------------

def calculate_checksum(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


# --------------------------------------------------
# 5. LOAD COURSE ASSET METADATA
# --------------------------------------------------

def load_course_metadata():

    metadata = {}

    if not COURSE_ASSETS_PATH.exists():
        return metadata

    with open(
        COURSE_ASSETS_PATH,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            file_name = row.get("file_name", "").strip()

            if file_name:
                metadata[file_name] = row

    return metadata


# --------------------------------------------------
# 6. REGISTER ASSET
# --------------------------------------------------

def register_asset(
    file_path,
    owner_id=None,
    access_level="internal"
):

    file_path = Path(file_path).resolve()

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Asset file not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_TYPES:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if access_level not in ("internal", "restricted"):
        raise ValueError("Invalid access level")

    if access_level == "restricted" and owner_id is None:
        raise ValueError("Restricted assets must have an owner")

    if not file_path.is_relative_to(RAW_DIR.resolve()):
        raise ValueError(
            "Asset must be inside the data/raw directory"
        )

    if owner_id is not None:

        from backend.user_store import get_user_by_id

        user = get_user_by_id(int(owner_id))

        if user is None or user["is_active"] != 1:
            raise ValueError(
                "Owner must be an active registered user"
            )

        owner_id = str(owner_id)

    initialize_database()

    checksum = calculate_checksum(file_path)

    file_type = SUPPORTED_TYPES[extension]

    file_size = file_path.stat().st_size

    asset_id = str(uuid.uuid4())

    job_id = str(uuid.uuid4())

    now = datetime.now(timezone.utc).isoformat()

    relative_path = file_path.relative_to(
        BASE_DIR
    ).as_posix()

    course_metadata = load_course_metadata()

    source_metadata = course_metadata.get(
        file_path.name,
        {}
    )

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("PRAGMA foreign_keys = ON")

        existing = connection.execute(
            """
            SELECT asset_id
            FROM assets
            WHERE checksum = ?
            """,
            (checksum,)
        ).fetchone()

        if existing:

            return {
                "status": "duplicate",
                "asset_id": existing[0],
                "message": "Asset already registered"
            }

        connection.execute(
            """
            INSERT INTO assets (
                asset_id,
                file_name,
                file_path,
                file_type,
                file_extension,
                file_size,
                checksum,
                course_id,
                owner_id,
                access_level,
                source_metadata,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                asset_id,
                file_path.name,
                relative_path,
                file_type,
                extension,
                file_size,
                checksum,
                source_metadata.get("course_id"),
                owner_id,
                access_level,
                json.dumps(source_metadata),
                now
            )
        )

        connection.execute(
            """
            INSERT INTO processing_jobs (
                job_id,
                asset_id,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                job_id,
                asset_id,
                "pending",
                now,
                now
            )
        )

    return {
        "status": "registered",
        "asset_id": asset_id,
        "job_id": job_id,
        "file_name": file_path.name,
        "file_type": file_type,
        "processing_status": "pending"
    }


# --------------------------------------------------
# 7. UPDATE PROCESSING JOB STATUS
# --------------------------------------------------

def update_job_status(
    job_id,
    status,
    error_message=None
):

    allowed_statuses = (
        "pending",
        "processing",
        "completed",
        "failed"
    )

    if status not in allowed_statuses:
        raise ValueError("Invalid processing status")

    initialize_database()

    now = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute(
            """
            UPDATE processing_jobs
            SET status = ?,
                error_message = ?,
                updated_at = ?
            WHERE job_id = ?
            """,
            (
                status,
                error_message,
                now,
                job_id
            )
        )

    return cursor.rowcount > 0


# --------------------------------------------------
# 8. GET ALL REGISTERED ASSETS
# --------------------------------------------------

def get_all_assets():

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT *
            FROM assets
            ORDER BY created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 9. GET PROCESSING JOBS
# --------------------------------------------------

def get_processing_jobs():

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                j.job_id,
                j.asset_id,
                a.file_name,
                j.status,
                j.error_message,
                j.created_at,
                j.updated_at
            FROM processing_jobs j
            JOIN assets a
                ON j.asset_id = a.asset_id
            ORDER BY j.created_at DESC
        """).fetchall()

    return [dict(row) for row in rows]


# --------------------------------------------------
# 10. INGEST ALL RAW ASSETS
# --------------------------------------------------

def ingest_all_assets():

    initialize_database()

    if not RAW_DIR.exists():
        raise FileNotFoundError(
            "Raw data directory does not exist"
        )

    files = sorted(
        file_path
        for file_path in RAW_DIR.rglob("*")
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_TYPES
    )

    print("\nMULTIMODAL ASSET REGISTRY")
    print("=" * 55)

    print("Files discovered:", len(files))

    results = []

    for file_path in files:

        print("\nRegistering:", file_path.name)

        try:

            result = register_asset(file_path)

            results.append(result)

            print("Status:", result["status"])

            if result["status"] == "registered":
                print("Asset ID:", result["asset_id"])
                print("Job ID:", result["job_id"])

        except Exception as error:

            print("Registration failed:", str(error))

            results.append({
                "file_name": file_path.name,
                "status": "failed",
                "error": str(error)
            })

    registered = sum(
        result["status"] == "registered"
        for result in results
    )

    duplicates = sum(
        result["status"] == "duplicate"
        for result in results
    )

    failed = sum(
        result["status"] == "failed"
        for result in results
    )

    print("\nREGISTRATION SUMMARY")
    print("=" * 55)

    print("Total discovered:", len(files))
    print("Newly registered:", registered)
    print("Duplicates:", duplicates)
    print("Failed:", failed)

    print("Database:", DB_PATH)

    return results


# --------------------------------------------------
# 11. NORMALIZE SOURCE PATHS
# --------------------------------------------------

def _normalise_path(value):

    if not value:
        return ""

    return str(value).replace("\\", "/").strip().lower()


# --------------------------------------------------
# 12. SYNCHRONIZE CHROMADB PERMISSIONS
# --------------------------------------------------

def sync_chroma_permissions():
    """
    Synchronize asset permissions with matching ChromaDB evidence.

    Evidence mapping:
      - course_document -> registered PDF
      - video_transcript -> video and transcript assets
      - video_frame -> original video
      - video_visual_analysis -> original video
      - learner_comment -> student_comments.csv
      - quiz_analytics -> quiz_responses.csv,
                          student_comments.csv,
                          video_topics.csv

    Derived evidence inherits the restrictions of its sources.
    Conflicting or missing restricted owners fail closed.
    """

    from ai.rag_pipeline import get_collection

    assets = get_all_assets()

    assets_by_name = {
        asset["file_name"]: asset
        for asset in assets
    }

    assets_by_path = {
        _normalise_path(asset["file_path"]): asset
        for asset in assets
    }

    course_metadata = load_course_metadata()

    video_assets = {}

    for file_name, metadata in course_metadata.items():

        video_id = metadata.get("video_id")

        asset = assets_by_name.get(file_name)

        if video_id and asset:
            video_assets[video_id] = asset

    collection = get_collection()

    total = collection.count()

    if total == 0:
        return {
            "updated": 0,
            "unmapped": 0
        }

    records = collection.get(
        limit=total,
        include=["metadatas"]
    )

    updated_ids = []
    updated_metadatas = []

    unmapped = 0

    for record_id, metadata in zip(
        records["ids"],
        records["metadatas"]
    ):

        modality = metadata.get("modality")
        source_file = metadata.get("source_file")
        source_location = metadata.get("source_location")
        video_id = metadata.get("video_id")

        source_assets = []

        # PDF documents
        if modality == "course_document":

            source = (
                source_file
                or str(source_location).split("#")[0]
            )

            asset = assets_by_path.get(
                _normalise_path(source)
            )

            if asset:
                source_assets.append(asset)

        # Video transcripts
        elif modality == "video_transcript":

            video_asset = video_assets.get(video_id)

            transcript_asset = assets_by_name.get(
                "video_transcript.json"
            )

            if video_asset:
                source_assets.append(video_asset)

            if transcript_asset:
                source_assets.append(transcript_asset)

        # Video frames and visual analysis
        elif modality in (
            "video_frame",
            "video_visual_analysis"
        ):

            video_asset = video_assets.get(video_id)

            if video_asset:
                source_assets.append(video_asset)

        # Learner comments
        elif modality == "learner_comment":

            comment_asset = assets_by_name.get(
                "student_comments.csv"
            )

            if comment_asset:
                source_assets.append(comment_asset)

        # Derived quiz analytics
        elif modality == "quiz_analytics":

            source_names = (
                "quiz_responses.csv",
                "student_comments.csv",
                "video_topics.csv"
            )

            for name in source_names:

                asset = assets_by_name.get(name)

                if asset:
                    source_assets.append(asset)

        else:
            unmapped += 1
            continue

        if not source_assets:
            unmapped += 1
            continue

        restricted_assets = [
            asset
            for asset in source_assets
            if asset["access_level"] == "restricted"
        ]

        if not restricted_assets:

            effective_access = "internal"
            effective_owner = 0

        else:

            restricted_owners = set()

            missing_owner = False

            for asset in restricted_assets:

                if asset["owner_id"] is None:
                    missing_owner = True
                    continue

                restricted_owners.add(
                    int(asset["owner_id"])
                )

            if missing_owner or len(restricted_owners) != 1:

                effective_access = "restricted"
                effective_owner = -1

            else:

                effective_access = "restricted"
                effective_owner = next(
                    iter(restricted_owners)
                )

        if (
            metadata.get("access_level") != effective_access
            or metadata.get("owner_id") != effective_owner
        ):

            updated_metadata = dict(metadata)

            updated_metadata["access_level"] = effective_access
            updated_metadata["owner_id"] = effective_owner

            updated_ids.append(record_id)
            updated_metadatas.append(updated_metadata)

    if updated_ids:

        collection.update(
            ids=updated_ids,
            metadatas=updated_metadatas
        )

    result = {
        "updated": len(updated_ids),
        "unmapped": unmapped
    }

    print("\nCHROMADB PERMISSION SYNCHRONIZATION")
    print("=" * 50)
    print("Updated records:", result["updated"])
    print("Unmapped records:", result["unmapped"])

    return result


# --------------------------------------------------
# 13. UPDATE ASSET OWNERSHIP AND PERMISSIONS
# --------------------------------------------------

def update_asset_permissions(asset_id, owner_id, access_level):
    """
    Update asset ownership and synchronize ChromaDB permissions.
    """

    if access_level not in ("internal", "restricted"):
        raise ValueError("Invalid access level")

    if access_level == "restricted" and owner_id is None:
        raise ValueError(
            "Restricted assets must have an owner"
        )

    if owner_id is not None:

        from backend.user_store import get_user_by_id

        user = get_user_by_id(int(owner_id))

        if user is None or user["is_active"] != 1:
            raise ValueError(
                "Owner must be an active registered user"
            )

        owner_id = str(owner_id)

    initialize_database()

    # Save existing permissions for rollback.
    with sqlite3.connect(DB_PATH) as connection:

        previous = connection.execute(
            """
            SELECT owner_id, access_level
            FROM assets
            WHERE asset_id = ?
            """,
            (asset_id,)
        ).fetchone()

        if previous is None:
            return False

        connection.execute(
            """
            UPDATE assets
            SET owner_id = ?,
                access_level = ?
            WHERE asset_id = ?
            """,
            (owner_id, access_level, asset_id)
        )

    # Synchronize ChromaDB permissions.
    try:

        result = sync_chroma_permissions()

        print(
            "ChromaDB permission synchronization:",
            result
        )

    except Exception:

        # Roll back the asset registry update if sync fails.
        with sqlite3.connect(DB_PATH) as connection:

            connection.execute(
                """
                UPDATE assets
                SET owner_id = ?,
                    access_level = ?
                WHERE asset_id = ?
                """,
                (
                    previous[0],
                    previous[1],
                    asset_id
                )
            )

        raise

    return True


# --------------------------------------------------
# 14. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    ingest_all_assets()

