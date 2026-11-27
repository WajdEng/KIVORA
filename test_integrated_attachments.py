import os
import uuid
import auth
import database
import operations

database.create_tables()

u1 = "owner_" + uuid.uuid4().hex[:8]
u2 = "other_" + uuid.uuid4().hex[:8]

id1 = None
id2 = None
account_id = None
attachment_id = None
encrypted_path = None

test_file = "sample_test.txt"
original_content = b"KIVORA INTEGRATED SECURITY TEST"

try:
    with open(test_file, "wb") as f:
        f.write(original_content)
    ok1, _ = auth.register_user(u1, "TestLogin123!")
    ok2, _ = auth.register_user(u2, "TestLogin123!")
    assert ok1 and ok2
    print("1. Register: PASS")

    success1, id1 = auth.login_user(u1, "TestLogin123!")
    success2, id2 = auth.login_user(u2, "TestLogin123!")
    assert success1 and success2
    print("2. Login: PASS")

    account_id = operations.save_account(
        id1, "Test Account", "test@gmail.com", "Secret123!"
    )
    assert account_id
    print("3. Create account: PASS")

    added = operations.add_attachment(
        account_id, "sample_test.txt", test_file, "text/plain", id1
    )
    assert added
    print("4. Owner adds encrypted attachment: PASS")

    files = operations.get_attachments(account_id, id1)
    assert len(files) == 1
    encrypted_path = files[0]["file_path"]
    attachment_id = files[0]["id"]
    assert os.path.isfile(encrypted_path)
    print("5. Encrypted file exists: PASS")

    with open(encrypted_path, "rb") as f:
        encrypted_content = f.read()

    assert original_content not in encrypted_content
    print("6. Original content is encrypted: PASS")

    decrypted = operations.get_attachment_content(attachment_id, id1)
    assert decrypted == original_content
    print("7. Owner can decrypt original content: PASS")

    other_content = operations.get_attachment_content(attachment_id, id2)
    assert other_content is None
    print("8. Other user cannot read attachment: PASS")

    other_delete = operations.delete_attachment(attachment_id, id2)
    assert not other_delete
    assert os.path.isfile(encrypted_path)
    print("9. Other user cannot delete attachment: PASS")

    owner_delete = operations.delete_attachment(attachment_id, id1)
    assert owner_delete
    assert not os.path.exists(encrypted_path)
    print("10. Owner deletes attachment and encrypted file: PASS")

    print("ALL INTEGRATED ATTACHMENT TESTS PASSED!")
finally:
    conn = database.connect_db()
try:
    conn.execute("""
            DELETE FROM attachments
            WHERE owner_id IN (
                SELECT id FROM users WHERE username IN (?, ?)
            )
        """, (u1, u2))
    conn.execute("""
            DELETE FROM saved_accounts
            WHERE user_id IN (
                SELECT id FROM users WHERE username IN (?, ?)
            )
        """, (u1, u2))

    conn.execute(
            "DELETE FROM users WHERE username IN (?, ?)",
            (u1, u2)
        )
    conn.commit()
finally:
    conn.close()

if encrypted_path and os.path.isfile(encrypted_path):
    os.remove(encrypted_path)

if os.path.exists(test_file):
    os.remove(test_file)

print("11. Cleanup: PASS")