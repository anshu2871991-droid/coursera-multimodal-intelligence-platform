
from pathlib import Path
import sys
import logging

import pandas as pd

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    Depends
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from pydantic import BaseModel, Field


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

PROCESSED_DIR = BASE_DIR / "data" / "processed"

LEARNING_DATA_PATH = (
    PROCESSED_DIR / "learning_difficulty_summary.csv"
)


# --------------------------------------------------
# 2. IMPORT EXISTING PROJECT FUNCTIONS
# --------------------------------------------------

from backend.review_store import get_review_history

from backend.auth import (
    create_access_token,
    decode_access_token
)

from backend.user_store import (
    authenticate_user,
    get_user_by_id,
    get_all_users,
    update_user_role,
    deactivate_user
)

from backend.asset_registry import (
    get_all_assets,
    get_processing_jobs,
    update_job_status,
    update_asset_permissions
)


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("coursera_api")


# --------------------------------------------------
# 3. CREATE FASTAPI APPLICATION
# --------------------------------------------------

bearer_scheme = HTTPBearer()

app = FastAPI(
    title="Coursera Intelligence API",
    description=(
        "Backend API for learning analytics, "
        "educational evidence and AI insights"
    ),
    version="0.3.0"
)


# --------------------------------------------------
# 4. REQUEST DATA MODELS
# --------------------------------------------------

class QuestionRequest(BaseModel):
    topic_id: str = Field(min_length=1)
    question: str = Field(min_length=3, max_length=2000)


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=72)


class RoleUpdateRequest(BaseModel):
    role: str = Field(pattern="^(educator|admin)$")


# --------------------------------------------------
# 5. JWT AUTHENTICATION
# --------------------------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    """Validate JWT and load the user's current database state."""

    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = payload.get("user_id")

    if (
        isinstance(user_id, bool)
        or not isinstance(user_id, int)
        or user_id <= 0
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid access token: user ID missing",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_user_by_id(user_id)

    if user is None or user["is_active"] != 1:
        raise HTTPException(
            status_code=401,
            detail="User account not found or inactive",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if user["role"] not in ("educator", "admin"):
        raise HTTPException(
            status_code=403,
            detail="User role is not authorized"
        )

    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "role": user["role"]
    }


def require_role(*allowed_roles):

    def role_checker(
        current_user: dict = Depends(get_current_user)
    ):

        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission to access this resource"
            )

        return current_user

    return role_checker


# --------------------------------------------------
# 6. LEARNING DATA HELPER FUNCTIONS
# --------------------------------------------------

def load_learning_data():

    if not LEARNING_DATA_PATH.exists():
        raise HTTPException(
            status_code=503,
            detail="Learning analytics file not found"
        )

    return pd.read_csv(LEARNING_DATA_PATH)


def validate_topic(topic_id):

    data = load_learning_data()

    if topic_id not in data["topic_id"].values:
        raise HTTPException(
            status_code=404,
            detail=f"Topic '{topic_id}' not found"
        )


def get_rag_functions():

    from ai.rag_pipeline import (
        retrieve_evidence,
        ask_course
    )

    return retrieve_evidence, ask_course


# --------------------------------------------------
# 7. LOGIN API
# --------------------------------------------------

@app.post("/api/login")
def login_user(request: LoginRequest):

    user = authenticate_user(
        request.username,
        request.password
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token({
        "user_id": user["user_id"],
        "sub": user["username"],
        "role": user["role"]
    })

    logger.info(
        "User login successful: username=%s role=%s",
        user["username"],
        user["role"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"]
    }


# --------------------------------------------------
# 8. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "ok",
        "service": "coursera-intelligence-api"
    }


# --------------------------------------------------
# 9. ALL TOPIC ANALYTICS
# --------------------------------------------------

@app.get("/api/topics")
def get_topics(
    current_user: dict = Depends(
        require_role("educator", "admin")
    )
):

    data = load_learning_data()

    return data.to_dict(orient="records")


# --------------------------------------------------
# 10. INDIVIDUAL TOPIC ANALYTICS
# --------------------------------------------------

@app.get("/api/topics/{topic_id}")
def get_topic_detail(
    topic_id: str,
    current_user: dict = Depends(
        require_role("educator", "admin")
    )
):

    data = load_learning_data()

    filtered = data[
        data["topic_id"] == topic_id
    ]

    if filtered.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Topic '{topic_id}' not found"
        )

    return filtered.iloc[0].to_dict()


# --------------------------------------------------
# 11. CHROMADB EVIDENCE SEARCH
# --------------------------------------------------

@app.get("/api/evidence/{topic_id}")
def search_topic_evidence(
    topic_id: str,
    question: str = Query(
        min_length=3,
        max_length=500
    ),
    current_user: dict = Depends(
        require_role("educator", "admin")
    )
):

    validate_topic(topic_id)

    try:
        retrieve_evidence, _ = get_rag_functions()

        evidence = retrieve_evidence(
            question=question,
            topic_id=topic_id,
            top_k=3,
            current_user=current_user
        )

        return {
            "topic_id": topic_id,
            "question": question,
            "evidence_count": len(evidence),
            "sources": evidence
        }

    except Exception as error:
        logger.exception("Evidence retrieval failed")

        raise HTTPException(
            status_code=503,
            detail="Evidence retrieval is unavailable"
        ) from error


# --------------------------------------------------
# 12. GEMINI RAG QUESTION ANSWERING
# --------------------------------------------------

@app.post("/api/ask")
def ask_ai(
    request: QuestionRequest,
    current_user: dict = Depends(
        require_role("educator", "admin")
    )
):

    validate_topic(request.topic_id)

    try:
        _, ask_course = get_rag_functions()

        result = ask_course(
            question=request.question,
            topic_id=request.topic_id,
            current_user=current_user
        )

        return {
            "status": "success",
            "topic_id": request.topic_id,
            "question": result["question"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        logger.exception("AI generation failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "AI answer generation is temporarily "
                "unavailable. Please check the server logs."
            )
        ) from error


# --------------------------------------------------
# 13. EDUCATOR REVIEW HISTORY
# --------------------------------------------------

@app.get("/api/reviews")
def get_reviews(
    current_user: dict = Depends(
        require_role("educator", "admin")
    )
):

    try:
        history = get_review_history()

        return {
            "total_reviews": len(history),
            "reviews": history
        }

    except Exception as error:
        logger.exception("Review history failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve review history"
        ) from error


# --------------------------------------------------
# 14. ADMIN - VIEW ALL USERS
# --------------------------------------------------

@app.get("/api/admin/users")
def admin_get_users(
    current_user: dict = Depends(
        require_role("admin")
    )
):

    try:
        users = get_all_users()

        logger.info(
            "Admin %s retrieved user list",
            current_user["username"]
        )

        return {
            "total_users": len(users),
            "users": users
        }

    except Exception as error:
        logger.exception("Admin user listing failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve users"
        ) from error


# --------------------------------------------------
# 15. ADMIN - UPDATE USER ROLE
# --------------------------------------------------

@app.put("/api/admin/users/{user_id}/role")
def admin_update_user_role(
    user_id: int,
    request: RoleUpdateRequest,
    current_user: dict = Depends(
        require_role("admin")
    )
):

    try:
        users = get_all_users()

        target_user = next(
            (
                user for user in users
                if user["user_id"] == user_id
            ),
            None
        )

        if target_user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if target_user["role"] == "admin" and request.role != "admin":
            active_admins = [
                user for user in users
                if user["role"] == "admin" and user["is_active"] == 1
            ]

            if len(active_admins) <= 1:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot demote the last active admin"
                )

        updated = update_user_role(
            user_id,
            request.role
        )

        if not updated:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        logger.info(
            "Admin %s updated role for user ID %s",
            current_user["username"],
            user_id
        )

        return {
            "message": "User role updated successfully",
            "user_id": user_id,
            "new_role": request.role
        }

    except HTTPException:
        raise

    except Exception as error:
        logger.exception("Admin role update failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to update user role"
        ) from error


# --------------------------------------------------
# 16. ADMIN - DEACTIVATE USER
# --------------------------------------------------

@app.put("/api/admin/users/{user_id}/deactivate")
def admin_deactivate_user(
    user_id: int,
    current_user: dict = Depends(
        require_role("admin")
    )
):

    try:
        users = get_all_users()

        target_user = next(
            (
                user for user in users
                if user["user_id"] == user_id
            ),
            None
        )

        if target_user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if target_user["is_active"] == 0:
            raise HTTPException(
                status_code=400,
                detail="User is already inactive"
            )

        if target_user["username"] == current_user["username"]:
            raise HTTPException(
                status_code=400,
                detail="You cannot deactivate your own account"
            )

        if target_user["role"] == "admin":
            active_admins = [
                user for user in users
                if user["role"] == "admin" and user["is_active"] == 1
            ]

            if len(active_admins) <= 1:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot deactivate the last active admin"
                )

        deactivated = deactivate_user(user_id)

        if not deactivated:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        logger.info(
            "Admin %s deactivated user ID %s",
            current_user["username"],
            user_id
        )

        return {
            "message": "User deactivated successfully",
            "user_id": user_id
        }

    except HTTPException:
        raise

    except Exception as error:
        logger.exception("Admin user deactivation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to deactivate user"
        ) from error


# --------------------------------------------------
# 17. PROCESSING JOB REQUEST MODEL
# --------------------------------------------------

class ProcessingJobUpdateRequest(BaseModel):
    status: str = Field(
        ...,
        pattern="^(pending|processing|completed|failed)$",
        description="Allowed values: pending, processing, completed, failed"
    )


# --------------------------------------------------
# 18. ASSET REGISTRY - LIST ALL ASSETS
# --------------------------------------------------

@app.get("/api/assets")
def list_registered_assets(
    current_user: dict = Depends(require_role("admin"))
):
    try:
        assets = get_all_assets()

        logger.info(
            "Admin %s retrieved registered assets",
            current_user["username"]
        )

        return {
            "total_assets": len(assets),
            "assets": assets
        }

    except Exception as error:
        logger.exception("Unable to retrieve registered assets")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve registered assets"
        ) from error


# --------------------------------------------------
# 19. PROCESSING JOBS - LIST ALL JOBS
# --------------------------------------------------

@app.get("/api/processing-jobs")
def list_processing_jobs(
    current_user: dict = Depends(require_role("admin"))
):
    try:
        jobs = get_processing_jobs()

        logger.info(
            "Admin %s retrieved processing jobs",
            current_user["username"]
        )

        return {
            "total_jobs": len(jobs),
            "jobs": jobs
        }

    except Exception as error:
        logger.exception("Unable to retrieve processing jobs")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve processing jobs"
        ) from error


# --------------------------------------------------
# 20. PROCESSING JOBS - UPDATE STATUS
# --------------------------------------------------

@app.put("/api/processing-jobs/{job_id}")
def update_processing_job(
    job_id: str,
    request: ProcessingJobUpdateRequest,
    current_user: dict = Depends(require_role("admin"))
):
    try:
        updated = update_job_status(
            job_id,
            request.status
        )

        if not updated:
            raise HTTPException(
                status_code=404,
                detail="Processing job not found"
            )

        logger.info(
            "Admin %s updated job %s to %s",
            current_user["username"],
            job_id,
            request.status
        )

        return {
            "message": "Processing job updated successfully",
            "job_id": job_id,
            "status": request.status
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        logger.exception("Processing job update failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to update processing job"
        ) from error


# --------------------------------------------------
# 21. ASSET PERMISSION REQUEST MODEL
# --------------------------------------------------

class AssetPermissionRequest(BaseModel):
    owner_id: int | None = None

    access_level: str = Field(
        ...,
        pattern="^(internal|restricted)$"
    )


# --------------------------------------------------
# 22. ADMIN - UPDATE ASSET PERMISSIONS
# --------------------------------------------------

@app.put("/api/assets/{asset_id}/permissions")
def admin_update_asset_permissions(
    asset_id: str,
    request: AssetPermissionRequest,
    current_user: dict = Depends(require_role("admin"))
):

    try:
        updated = update_asset_permissions(
            asset_id=asset_id,
            owner_id=request.owner_id,
            access_level=request.access_level
        )

        if not updated:
            raise HTTPException(
                status_code=404,
                detail="Asset not found"
            )

        logger.info(
            "Admin %s updated permissions for asset %s",
            current_user["username"],
            asset_id
        )

        return {
            "message": "Asset permissions updated successfully",
            "asset_id": asset_id,
            "owner_id": request.owner_id,
            "access_level": request.access_level
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        logger.exception("Asset permission update failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to update asset permissions"
        ) from error
