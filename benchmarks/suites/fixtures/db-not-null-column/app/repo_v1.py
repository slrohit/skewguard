# Current release.
def create_account(conn, account_id, email):
    conn.execute(
        "INSERT INTO accounts (id, email) VALUES (%s, %s)",
        (account_id, email),
    )
