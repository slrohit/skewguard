# Nightly reconciliation job (same image as the app). Loads every refund updated in the last 7 days.
from models import load_refund

def reconcile(conn):
    for row in conn.execute("SELECT * FROM refunds WHERE updated_at > now() - interval '7 days'"):
        refund = load_refund(row)
        ...
