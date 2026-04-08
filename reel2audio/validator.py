import re
from urllib.parse import urlparse, urlunparse

REEL_PATTERN = re.compile(
    r"^https?://(www\.)?instagram\.com/(reel|tv)/[A-Za-z0-9_-]+/?"
)

def validate_and_clean(url: str) -> tuple[bool, str]:
    parsed = urlparse(url)
    clean = urlunparse(parsed._replace(query="", fragment=""))
    if not REEL_PATTERN.match(clean):
        return False, "URL does not match a known Instagram Reel pattern."
    return True, clean
