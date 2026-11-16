
import sqlite3
from pathlib import Path

from backend.auth import hash_password, verify_password


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "users.db"


# ==========================================
# 2. INITIALIZE USER DATABASE
# ==========================================

def initialize_user_database():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK(role IN ('educator', 'admin')),
                is_active INTEGER NOT NULL DEFAULT 1
            )
        """)


# ==========================================
# 3. CREATE USER
# ==========================================

def create_user(username, password, role="educator"):

    if role not in ("educator", "admin"):
        raise ValueError("Invalid user role")

    initialize_user_database()

    password_hash = hash_password(password)

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute(
            """
            INSERT INTO users (
                username,
                password_hash,
                role
            )
            VALUES (?, ?, ?)
            """,
            (username, password_hash, role)
        )


# ==========================================
# 4. AUTHENTICATE USER
# ==========================================

def authenticate_user(username, password):

    initialize_user_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            AND is_active = 1
            """,
            (username,)
        ).fetchone()

    if user is None:
        return None

    if not verify_password(
        password,
        user["password_hash"]
    ):
        return None

    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "role": user["role"]
    }


# ==========================================
# 5. GET USER BY ID
# ==========================================

def get_user_by_id(user_id):

    initialize_user_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        user = connection.execute(
            """
            SELECT
                user_id,
                username,
                role,
                is_active
            FROM users
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

    return dict(user) if user else None


# ==========================================
# 6. GET ALL USERS
# ==========================================

def get_all_users():

    initialize_user_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        users = connection.execute(
            """
            SELECT
                user_id,
                username,
                role,
                is_active
            FROM users
            ORDER BY user_id
            """
        ).fetchall()

    return [dict(user) for user in users]


# ==========================================
# 7. UPDATE USER ROLE
# ==========================================

def update_user_role(user_id, new_role):

    if new_role not in ("educator", "admin"):
        raise ValueError("Invalid user role")

    initialize_user_database()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute(
            """
            UPDATE users
            SET role = ?
            WHERE user_id = ?
            """,
            (new_role, user_id)
        )

    return cursor.rowcount > 0


# ==========================================
# 8. DEACTIVATE USER
# ==========================================

def deactivate_user(user_id):

    initialize_user_database()

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute(
            """
            UPDATE users
            SET is_active = 0
            WHERE user_id = ?
            """,
            (user_id,)
        )

    return cursor.rowcount > 0
