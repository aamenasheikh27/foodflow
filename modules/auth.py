import hashlib
from modules.db import get_conn


def hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password, user_type, location, role):
    conn = get_conn()
    try:
        conn.execute(
            """INSERT INTO users (username, password, user_type, location, role)
               VALUES (?, ?, ?, ?, ?)""",
            (username.strip(), hash_pw(password), user_type, location, role)
        )
        conn.commit()
        return True, "Registered successfully!"
    except Exception:
        return False, "Username already exists."
    finally:
        conn.close()


def login_user(username, password):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username.strip(), hash_pw(password))
    ).fetchone()
    conn.close()
    if row:
        user = dict(row)
        user.setdefault("role", "customer")
        return True, user
    return False, None


def is_admin(user):
    return bool(user and user.get("role") == "admin")
