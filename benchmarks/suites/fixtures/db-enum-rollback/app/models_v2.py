# Proposed release.
from enum import Enum

class RefundStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIALLY_REFUNDED = "partially_refunded"

def load_refund(row):
    return {"id": row["id"], "status": RefundStatus(row["status"])}

def mark_partial(conn, refund_id):
    conn.execute("UPDATE refunds SET status = 'partially_refunded' WHERE id = %s", (refund_id,))
