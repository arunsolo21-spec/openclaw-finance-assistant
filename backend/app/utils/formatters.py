import re
import math
from datetime import datetime, timezone
from typing import Optional, Union

def format_score(value: Union[int, float], precision: int = 3) -> float:
    if not isinstance(value, (int, float)):
        return 0.0
    return round(float(value), precision)

def normalize_confidence(value: Union[int, float]) -> float:
    if not isinstance(value, (int, float)):
        return 0.5
    clamped = max(0.0, min(1.0, float(value)))
    return round(clamped, 3)

def format_signal_label(signal: str) -> str:
    mapping = {"BUY": "Bullish", "SELL": "Bearish", "HOLD": "Neutral", "WATCH": "Monitor"}
    return mapping.get(signal.upper(), "Unknown")

def format_timestamp(iso_str: Optional[str] = None) -> str:
    if not iso_str:
        return datetime.now(timezone.utc).isoformat()
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    except (ValueError, AttributeError):
        return datetime.now(timezone.utc).isoformat()

def format_currency(value: Union[int, float], symbol: str = "$") -> str:
    try:
        return f"{symbol}{float(value):,.2f}"
    except (TypeError, ValueError):
        return f"{symbol}0.00"

def format_percentage(value: Union[int, float]) -> str:
    try:
        return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return "0.0%"

def clean_llm_text(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r'```(?:json)?\s*|\s*```', '', text).strip()
    cleaned = re.sub(r'[*_`#]', '', cleaned).strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)
    return cleaned if len(cleaned) > 10 else ""