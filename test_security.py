import uuid
import auth
import operations

u1 = "owner_" + uuid.uuid4().hex[:8]
u2 = "other_" + uuid.uuid4().hex[:8]

ok1, msg1 = auth.register_user(u1, "TestLogin123!")
ok2, msg2 = auth.register_user(u2, "TestLogin123!")

assert ok1, msg1
assert ok2, msg2
print("1. Register: PASS")

success1, id1 = auth.login_user(u1, "TestLogin123!")
success2, id2 = auth.login_user(u2, "TestLogin123!")

assert success1 and success2
print("2. Login: PASS")

account_id = operations.save_account(
    id1, "Private Gmail", "owner@gmail.com", "Secret123!"
)
assert account_id
print("3. Save: PASS")

assert operations.get_accounts(id2) == []
print("4. Other user cannot view: PASS")

updated = operations.update_account(
    account_id, id2, "Hacked App",
    "hacker@gmail.com", "Hacked123!"
)
assert updated is False
print("5. Other user cannot update: PASS")

deleted = operations.delete_account(account_id, id2)
assert deleted is False
print("6. Other user cannot delete: PASS")

accounts = operations.get_accounts(id1)
assert len(accounts) == 1
assert accounts[0]["app_name"] == "Private Gmail"
assert accounts[0]["password"] == "Secret123!"
print("7. Owner data remains safe: PASS")

deleted = operations.delete_account(account_id, id1)
assert deleted
assert operations.get_accounts(id1) == []
print("8. Owner can delete: PASS")

print("ALL SECURITY TESTS PASSED!")
import database

conn = database.connect_db()
try:
    conn.execute(
        "DELETE FROM saved_accounts WHERE user_id IN (?, ?)",
        (id1, id2)
    )
    conn.execute(
        "DELETE FROM users WHERE id IN (?, ?)",
        (id1, id2)
    )
    conn.commit()
finally:
    conn.close()

print("9. Cleanup: PASS")