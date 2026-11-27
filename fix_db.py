code = '''import sqlite3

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
        email TEXT,
        encrypted_password TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
""")

conn.commit()
conn.close()
def register_user(username, password):
conn = connect_db()
cursor = conn.cursor()
cursor.execute(
    "INSERT INTO users (username, password) VALUES (?, ?)",
    (username, password)
)

conn.commit()
conn.close()
def login_user(username, password):
conn = connect_db()
cursor = conn.cursor()
cursor.execute(
    "SELECT * FROM users WHERE username = ? AND password = ?",
    (username, password)
)

user = cursor.fetchone()
conn.close()
return user
def add_account(user_id, app_name, email, encrypted_password):
conn = connect_db()
cursor = conn.cursor()
cursor.execute("""
    INSERT INTO saved_accounts
    (user_id, app_name, email, encrypted_password)
    VALUES (?, ?, ?, ?)
""", (user_id, app_name, email, encrypted_password))

conn.commit()
conn.close()
def get_accounts(user_id):
conn = connect_db()
cursor = conn.cursor()
cursor.execute(
    "SELECT * FROM saved_accounts WHERE user_id = ?",
    (user_id,)
)

accounts = cursor.fetchall()
conn.close()
return accounts
def update_account(account_id, user_id, app_name, email, encrypted_password):
conn = connect_db()
cursor = conn.cursor()
cursor.execute("""
    UPDATE saved_accounts
    SET app_name = ?, email = ?, encrypted_password = ?
    WHERE id = ? AND user_id = ?
""", (app_name, email, encrypted_password, account_id, user_id))

updated = cursor.rowcount > 0
conn.commit()
conn.close()
return updated
def delete_account(account_id, user_id):
conn = connect_db()
cursor = conn.cursor()
cursor.execute(
    "DELETE FROM saved_accounts WHERE id = ? AND user_id = ?",
    (account_id, user_id)
)

deleted = cursor.rowcount > 0
conn.commit()
conn.close()
return deleted
if name == "main":
create_tables()
print("KIVORA Database created successfully!")
'''

with open("database.py", "w", encoding="utf-8") as f:
f.write(code.lstrip())

print("WRITTEN OK")