# Current release.
import base64, json

def encode(offset: int) -> str:
    return base64.urlsafe_b64encode(json.dumps({"o": offset}).encode()).decode()

def decode(cursor: str) -> int:
    return json.loads(base64.urlsafe_b64decode(cursor))["o"]
