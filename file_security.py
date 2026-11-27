import os
import uuid
from cryptography.fernet import Fernet

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "attachments_storage")
KEY_PATH = os.path.join(BASE_DIR, "secret.key")

def load_file_key():
    with open(KEY_PATH, "rb") as key_file:
        return key_file.read()

def encrypt_file(source_path):
    os.makedirs(STORAGE_DIR, exist_ok=True)
    key = load_file_key()
    f = Fernet(key)

    with open(source_path, "rb") as source_file:
        original_data = source_file.read()

    encrypted_data = f.encrypt(original_data)

    stored_name = uuid.uuid4().hex + ".enc"
    stored_path = os.path.join(STORAGE_DIR, stored_name)

    with open(stored_path, "wb") as encrypted_file:
        encrypted_file.write(encrypted_data)

    return stored_path
def decrypt_file(stored_path):
    safe_path = os.path.realpath(stored_path)
    safe_storage = os.path.realpath(STORAGE_DIR)
    if os.path.commonpath([safe_path, safe_storage]) != safe_storage:
       raise ValueError("Invalid file path")

    if not os.path.isfile(safe_path):
        raise FileNotFoundError("Encrypted file not found")

    key = load_file_key()
    f = Fernet(key)

    with open(safe_path, "rb") as encrypted_file:
        encrypted_data = encrypted_file.read()

    return f.decrypt(encrypted_data)
def delete_encrypted_file(stored_path):
    safe_path = os.path.realpath(stored_path)
    safe_storage = os.path.realpath(STORAGE_DIR)
    if os.path.commonpath([safe_path, safe_storage]) != safe_storage:
        raise ValueError("Invalid file path")

    if os.path.isfile(safe_path):
        os.remove(safe_path)
        return True

    return False