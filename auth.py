# ============================================================
# auth.py — Registration & login with bcrypt hashing
# ============================================================
import hashlib
import os
import json
from pathlib import Path
import db

SESSION_FILE = Path.home() / ".taskflow_session.json"


# ── Password helpers ────────────────────────────────────────
def _hash_password(plain: str) -> str:
    """SHA-256 + random salt (stored as salt:hash)."""
    salt   = os.urandom(32).hex()
    hashed = hashlib.sha256((salt + plain).encode()).hexdigest()
    return f"{salt}:{hashed}"


def _verify_password(plain: str, stored: str) -> bool:
    try:
        salt, hashed = stored.split(":", 1)
        return hashlib.sha256((salt + plain).encode()).hexdigest() == hashed
    except Exception:
        return False


# ── Public API ───────────────────────────────────────────────
def register(username: str, password: str):
    """
    Returns (True, user_id) on success,
            (False, error_message) on failure.
    """
    username = username.strip()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if db.get_user_by_username(username):
        return False, "Username already taken."
    try:
        uid = db.create_user(username, _hash_password(password))
        return True, uid
    except Exception as e:
        return False, str(e)


def login(username: str, password: str):
    """
    Returns (True, user_row) on success,
            (False, error_message) on failure.
    """
    user = db.get_user_by_username(username.strip())
    if not user:
        return False, "Invalid username or password."
    if not _verify_password(password, user["password"]):
        return False, "Invalid username or password."
    return True, user


# ── Session persistence ──────────────────────────────────────
def save_session(user: dict):
    try:
        SESSION_FILE.write_text(
            json.dumps({"id": user["id"], "username": user["username"]}),
            encoding="utf-8",
        )
    except Exception:
        pass


def load_session():
    try:
        if SESSION_FILE.exists():
            return json.loads(SESSION_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return None


def clear_session():
    try:
        SESSION_FILE.unlink(missing_ok=True)
    except Exception:
        pass