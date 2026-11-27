import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from database import connect_db
from cryptography.fernet import Fernet, InvalidToken

def register_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        hashed_password = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        conn.commit()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists!"
    finally:
        conn.close()

def login_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )
    user = cursor.fetchone()
    conn.close()
    if user and check_password_hash(user["password"], password):
        return True, user["id"]
    return False, None 

def save_account(user_id, app_name, email, password):
    encrypted_password = encrypt_password(password, load_key())

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO saved_accounts
        (user_id, app_name, email, encrypted_password)
        VALUES (?, ?, ?, ?)
    """,
        (user_id, app_name, email, encrypted_password),
    )

    conn.commit()
    conn.close()

    return cursor.lastrowid



def encrypt_password(password: str, key: bytes) -> str:
    f = Fernet(key)
    return f.encrypt(password.encode("utf-8")).decode("utf-8")


def decrypt_password(encrypted_password: str, key: bytes) -> str:
    f = Fernet(key)
    try:
        return f.decrypt(encrypted_password.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        raise ValueError()
    
def load_key():
     with open("secret.key", "rb") as key_file:
        return key_file.read() 