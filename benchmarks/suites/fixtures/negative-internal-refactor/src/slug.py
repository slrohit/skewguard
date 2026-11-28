import re
import unicodedata

def _strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))

def slugify(title: str) -> str:
    s = _strip_accents(title).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")
