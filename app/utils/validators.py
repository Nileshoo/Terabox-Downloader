import re

TERABOX_PATTERN = re.compile(r"^https?://(www\.)?terabox\.com/s/[\w-]+", re.IGNORECASE)


def is_valid_terabox_url(url: str) -> bool:
    return bool(TERABOX_PATTERN.match(url))
