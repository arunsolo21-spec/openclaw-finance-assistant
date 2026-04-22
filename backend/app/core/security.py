import re
import html
from .exceptions import ValidationError

TICKER_REGEX = re.compile(r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$")

def validate_ticker(ticker: str) -> str:
    cleaned = ticker.strip().upper()
    if not TICKER_REGEX.match(cleaned):
        raise ValidationError("Invalid ticker format. Use 1-5 uppercase letters, optionally with a dot suffix")
    return cleaned

def sanitize_input(text: str, max_length: int = 255) -> str:
    if not isinstance(text, str):
        return ""
    escaped = html.escape(text.strip())
    cleaned = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", escaped)
    return cleaned[:max_length]