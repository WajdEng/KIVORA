import database
import auth
import file_security
def save_account(user_id, app_name, email, password):
    return auth.save_account(user_id, app_name, email, password)

def get_accounts(user_id):
    accounts = database.get_accounts(user_id)
    key = auth.load_key()
    result = []
    for account in accounts:
        account_data = dict(account)
        account_data["password"] = auth.decrypt_password(
            account_data["encrypted_password"], key
        )
        result.append(account_data)
    return result

def update_account(account_id, user_id, app_name, email, password):
    key = auth.load_key()
    encrypted_password = auth.encrypt_password(password, key)
    return database.update_account(
        account_id, user_id, app_name, email, encrypted_password
    )

def delete_account(account_id, user_id):
    return database.delete_account(account_id, user_id)

def add_attachment(account_id, file_name, file_path, file_type, owner_id):
    accounts = database.get_accounts(owner_id)
    if not any(account["id"] == account_id for account in accounts):
        return False

    encrypted_path = file_security.encrypt_file(file_path)

    try:
        added = database.add_attachment(
            account_id,
            file_name,
            encrypted_path,
            file_type,
            owner_id
        )

        if not added:
            file_security.delete_encrypted_file(encrypted_path)

        return added

    except Exception:
        file_security.delete_encrypted_file(encrypted_path)
        raise
def get_attachments(account_id, owner_id):
    return database.get_attachments(account_id, owner_id)

def get_attachment_content(attachment_id, owner_id):
    attachment = database.get_attachment_by_id(
        attachment_id, owner_id
    )
    if attachment is None:
        return None

    return file_security.decrypt_file(attachment["file_path"])
def delete_attachment(attachment_id, owner_id):
    attachment = database.get_attachment_by_id(
         attachment_id, owner_id
    )
    if attachment is None:
        return False

    deleted = database.delete_attachment(
        attachment_id, owner_id
    )

    if deleted:
        file_security.delete_encrypted_file(
            attachment["file_path"]
        )

    return deleted