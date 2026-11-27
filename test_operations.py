import uuid
import auth
import operations
import database

username = "test_" + uuid.uuid4().hex[:8]

success, message = auth.register_user(username, "TestLogin123!")
assert success, message
print("1. Register: PASS")

success, user_id = auth.login_user(username, "TestLogin123!")
assert success, user_id
print("2. Login: PASS")

account_id = operations.save_account(
    user_id, "Test App", "test@example.com", "TestPass123!"
)
assert account_id
print("3. Add: PASS")

updated = operations.update_account(
    account_id, user_id, "Updated App",
    "new@example.com", "NewPass456!"
)
assert updated

accounts = operations.get_accounts(user_id)
assert accounts[0]["password"] == "NewPass456!"
assert accounts[0]["app_name"] == "Updated App"
print("4. Update: PASS")

deleted = operations.delete_account(account_id, user_id)
assert deleted
assert len(operations.get_accounts(user_id)) == 0
print("5. Delete: PASS")

print("ALL TESTS PASSED!")
conn = database.connect_db()
try:
    conn.execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )
    conn.commit()
finally:
    conn.close()

print("6. Cleanup: PASS")
