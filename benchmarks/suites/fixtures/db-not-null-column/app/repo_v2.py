# Proposed release.
def create_account(conn, account_id, email, region):
    conn.execute(
        "INSERT INTO accounts (id, email, region) VALUES (%s, %s, %s)",
        (account_id, email, region),
    )
