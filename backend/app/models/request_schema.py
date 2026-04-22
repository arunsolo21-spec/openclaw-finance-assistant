import re
from pydantic import BaseModel, field_validator

class AnalyzeRequest(BaseModel):
    ticker: str
    force_refresh: bool = False

    @field_validator("ticker", mode="before")
    @classmethod
    def normalize_ticker(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("Ticker must be a string")
        cleaned = v.strip().upper()
        if not re.match(r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$", cleaned):
            raise ValueError("Invalid ticker format")
        return cleaned