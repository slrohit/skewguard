# Proposed release.
COLUMNS = "id, owner_id, body, created_at, pinned_at"

def list_notes(conn, owner_id):
    return conn.execute(
        f"SELECT {COLUMNS} FROM notes WHERE owner_id = %s ORDER BY pinned_at DESC NULLS LAST, created_at DESC",
        (owner_id,))

def create_note(conn, owner_id, body):
    conn.execute("INSERT INTO notes (owner_id, body) VALUES (%s, %s)", (owner_id, body))

def pin(conn, note_id):
    conn.execute("UPDATE notes SET pinned_at = now() WHERE id = %s", (note_id,))
