from models.db import get_db


def create_user(full_name, email, hashed_password):
    db = get_db()
    db.execute("""
        INSERT INTO users (full_name, email, password)
        VALUES (?, ?, ?)
    """, (full_name, email, hashed_password))
    db.commit()


def get_user_by_email(email):
    db = get_db()
    user = db.execute("""
        SELECT * FROM users WHERE email = ?
    """, (email,)).fetchone()
    return user


def get_user_by_id(user_id):
    db = get_db()
    user = db.execute("""
        SELECT * FROM users WHERE id = ?
    """, (user_id,)).fetchone()
    return user