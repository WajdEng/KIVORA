import database
import auth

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
