# Current release.
COLUMNS = "id, owner_id, body, created_at"

def list_notes(conn, owner_id):
    return conn.execute(f"SELECT {COLUMNS} FROM notes WHERE owner_id = %s ORDER BY created_at DESC", (owner_id,))

def create_note(conn, owner_id, body):
    conn.execute("INSERT INTO notes (owner_id, body) VALUES (%s, %s)", (owner_id, body))
