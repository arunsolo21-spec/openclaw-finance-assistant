import os
import time
import logging
import signal
import sys
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
import httpx

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=True)
    
    APP_NAME: str = Field(default="Financial AI Pipeline")
    ENV: str = Field(default="development")
    API_KEY_NEWS: str = Field(default="")
    OPENAI_API_KEY: str = Field(default="")
    USE_OPENAI: bool = Field(default=False)
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434")
    OLLAMA_MODEL: str = Field(default="llama3.2:3b")
    FINBERT_MODEL: str = Field(default="ProsusAI/finbert")
    DB_PATH: str = Field(default="data/cache.db")
    REQUEST_TIMEOUT: int = Field(default=60, ge=1)
    NEWS_API_TIMEOUT: int = Field(default=15, ge=1)
    MAX_NEWS_ARTICLES: int = Field(default=10, ge=1, le=50)
    YFINANCE_TIMEOUT: int = Field(default=10, ge=1)
    LOG_LEVEL: str = Field(default="INFO")
    ENABLE_CACHE: bool = Field(default=True)
    CACHE_TTL_SECONDS: float = Field(default=3600.0, ge=60)
    ALLOWED_ORIGINS: str = Field(default="*")
    DEMO_MODE: bool = Field(default=False)
    DEBUG_MODE: bool = Field(default=False)
    CLI_DISPLAY: bool = Field(default=False)
    
    _ollama_cache_time: float = 0.0
    _ollama_cache_status: bool = False
    _ollama_cache_ttl: int = 300
    
    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        return v.upper() if v.upper() in valid else "INFO"
    
    def is_ollama_available(self) -> bool:
        now = time.time()
        if now - self._ollama_cache_time < self._ollama_cache_ttl:
            return self._ollama_cache_status
        try:
            with httpx.Client(timeout=3) as client:
                resp = client.get(f"{self.OLLAMA_BASE_URL}/api/tags")
                self._ollama_cache_status = resp.status_code == 200
        except Exception:
            self._ollama_cache_status = False
        self._ollama_cache_time = now
        return self._ollama_cache_status
    
    def validate_on_startup(self) -> List[str]:
        errors = []
        if not self.API_KEY_NEWS:
            logging.warning("API_KEY_NEWS not configured. Fallback news will be used.")
        if self.USE_OPENAI and not self.OPENAI_API_KEY:
            errors.append("USE_OPENAI=true but OPENAI_API_KEY is missing")
        if not self.USE_OPENAI and not self.is_ollama_available():
            errors.append(f"Ollama unreachable at {self.OLLAMA_BASE_URL}")
        return errors
    
    def get_ai_backend_status(self) -> str:
        if self.USE_OPENAI and self.OPENAI_API_KEY:
            return "OpenAI (gpt-4o-mini)"
        if self.is_ollama_available():
            return f"Ollama ({self.OLLAMA_MODEL})"
        return "Rule-based fallback only"

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

settings = get_settings()

def get_ai_backend_status() -> str:
    return settings.get_ai_backend_status()

def validate_config_on_startup() -> bool:
    errors = settings.validate_on_startup()
    if errors:
        for e in errors:
            logging.error(f"Config error: {e}")
        return False
    logging.info("Configuration validated successfully")
    return True

def setup_signal_handlers():
    def handle_exit(signum, frame):
        print("\n[OPENCLAW] Shutdown signal received. Exiting gracefully...", flush=True)
        sys.exit(0)
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)