# Proposed release.
import base64, json

def encode(last_id: int, last_ts: str) -> str:
    return base64.urlsafe_b64encode(json.dumps({"id": last_id, "ts": last_ts}).encode()).decode()

def decode(cursor: str) -> tuple[int, str]:
    d = json.loads(base64.urlsafe_b64decode(cursor))
    return d["id"], d["ts"]
