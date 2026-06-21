import re
from typing import Optional

TERMS = ["Summer 2026", "Fall 2026", "Spring 2027", "Summer 2027"]

# Order matters: most specific season+year patterns first, bare-year fallbacks last.
_PATTERNS = [
    (re.compile(r"fall\s*'?\s*(?:20)?26", re.I), "Fall 2026"),
    (re.compile(r"(?:sept(?:ember)?|sep)\D{0,15}dec(?:ember)?\s*'?\s*(?:20)?26", re.I), "Fall 2026"),
    (re.compile(r"spring\s*'?\s*(?:20)?27", re.I), "Spring 2027"),
    (re.compile(r"summer\s*'?\s*(?:20)?27", re.I), "Summer 2027"),
    (re.compile(r"summer\s*'?\s*(?:20)?26", re.I), "Summer 2026"),
    (re.compile(r"\b20\s*27\b", re.I), "Summer 2027"),
    (re.compile(r"\b20\s*26\b", re.I), "Summer 2026"),
]


def detect_term(text: str, default: Optional[str] = None) -> Optional[str]:
    """Scan free text for an explicit application term. Falls back to `default`."""
    if not text:
        return default
    for pattern, term in _PATTERNS:
        if pattern.search(text):
            return term
    return default
