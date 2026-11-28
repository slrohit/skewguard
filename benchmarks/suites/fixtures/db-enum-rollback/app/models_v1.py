# Current release.
from enum import Enum

class RefundStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"

def load_refund(row):
    return {"id": row["id"], "status": RefundStatus(row["status"])}
