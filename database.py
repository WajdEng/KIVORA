import sqlite3

def connect_db():
    conn = sqlite3.connect("kivora.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        app_name TEXT NOT NULL,
        email TEXT NOT NULL,
        encrypted_password TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attachments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
         account_id INTEGER NOT NULL,
        file_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_type TEXT NOT NULL,
        owner_id INTEGER NOT NULL,
        FOREIGN KEY (account_id) REFERENCES saved_accounts(id) ON DELETE CASCADE,
        FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()
    print("تم إنشاء الجداول بنجاح!")
def get_accounts(user_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM saved_accounts WHERE user_id = ?", (user_id,))
        rows = cursor.fetchall()
        return rows
    finally:
        conn.close()

def update_account(account_id, user_id, app_name, email, encrypted_password):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE saved_accounts SET app_name = ?, email = ?, encrypted_password = ? WHERE id = ? AND user_id = ?", (app_name, email, encrypted_password, account_id, user_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

def delete_account(account_id, user_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM saved_accounts WHERE id = ? AND user_id = ?", (account_id, user_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

def get_attachment_by_id(attachment_id, owner_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM attachments
            WHERE id = ? AND owner_id = ?
        """, (attachment_id, owner_id))
        return cursor.fetchone()
    finally:
        conn.close()        

def add_attachment(account_id, file_name, file_path, file_type, owner_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO attachments
            (account_id, file_name, file_path, file_type, owner_id)
            SELECT ?, ?, ?, ?, ?
            WHERE EXISTS (
                SELECT 1 FROM saved_accounts
                WHERE id = ? AND user_id = ?
            )
        """, (account_id, file_name, file_path, file_type,
              owner_id, account_id, owner_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

def get_attachments(account_id, owner_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM attachments
            WHERE account_id = ? AND owner_id = ?
        """, (account_id, owner_id))
        return cursor.fetchall()
    finally:
        conn.close()

def delete_attachment(attachment_id, owner_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM attachments
            WHERE id = ? AND owner_id = ?
        """, (attachment_id, owner_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()



