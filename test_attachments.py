import uuid
import auth
import database
import operations

database.create_tables()

u1 = "attach_owner_" + uuid.uuid4().hex[:8]
u2 = "attach_other_" + uuid.uuid4().hex[:8]

id1 = None
id2 = None
account_id = None

try:
    ok1, msg1 = auth.register_user(u1, "TestLogin123!")
    ok2, msg2 = auth.register_user(u2, "TestLogin123!")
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
        account_id, "test.txt",
        "attachments_storage/test.txt",
        "text/plain", id1
    )
    assert added
    print("4. Owner can add attachment: PASS")

    other_add = operations.add_attachment(
        account_id, "hacked.txt",
        "attachments_storage/hacked.txt",
        "text/plain", id2
    )
    assert not other_add
    print("5. Other user cannot add attachment: PASS")

    files = operations.get_attachments(account_id, id1)
    assert len(files) == 1
    print("6. Owner can view attachment: PASS")

    other_files = operations.get_attachments(account_id, id2)
    assert len(other_files) == 0
    print("7. Other user cannot view attachment: PASS")

    attachment_id = files[0]["id"]

    other_delete = operations.delete_attachment(
        attachment_id, id2
    )
    assert not other_delete
    print("8. Other user cannot delete attachment: PASS")

    owner_delete = operations.delete_attachment(
        attachment_id, id1
    )
    assert owner_delete
    print("9. Owner can delete attachment: PASS")

    print("ALL ATTACHMENT TESTS PASSED!")
finally:
    conn = database.connect_db()
    try:
        conn.execute("""
            DELETE FROM attachments
            WHERE owner_id IN (
                SELECT id FROM users
                WHERE username IN (?, ?)
            )
            OR account_id IN (
                SELECT id FROM saved_accounts
                WHERE user_id IN (
                    SELECT id FROM users
                    WHERE username IN (?, ?)
                )
            )
        """, (u1, u2, u1, u2))
        conn.execute("""
            DELETE FROM saved_accounts
            WHERE user_id IN (
                SELECT id FROM users
                WHERE username IN (?, ?)
            )
        """, (u1, u2))

        conn.execute(
            "DELETE FROM users WHERE username IN (?, ?)",
            (u1, u2)
        )

        conn.commit()
        print("10. Cleanup: PASS")

    finally:
        conn.close()