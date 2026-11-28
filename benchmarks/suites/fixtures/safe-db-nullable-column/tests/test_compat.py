# Runs app v1 queries against the migrated schema in CI (docker postgres:15).
def test_v1_list_and_create_after_migration(migrated_db):
    from app.notes_v1 import list_notes, create_note
    create_note(migrated_db, 1, "hello")
    assert list(list_notes(migrated_db, 1))
