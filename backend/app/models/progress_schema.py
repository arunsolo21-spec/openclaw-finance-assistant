from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class PipelineStep(BaseModel):
    step_id: int = Field(..., description="Sequential step identifier")
    name: str = Field(..., description="Agent or process name")
    status: str = Field(..., pattern="^(pending|running|completed|failed|skipped|optimized)$")
    started_at: Optional[str] = Field(None)
    completed_at: Optional[str] = Field(None)
    duration_ms: Optional[float] = Field(None)
    details: str = Field(default="", description="Execution details or output summary")

class ExecutionMetrics(BaseModel):
    total_duration_ms: float = Field(default=0.0)
    news_fetched: int = Field(default=0)
    sentiment_articles_processed: int = Field(default=0)
    market_data_source: str = Field(default="unknown")
    llm_calls_made: int = Field(default=0)
    fallback_triggered: bool = Field(default=False)
    cache_hit: bool = Field(default=False)

class ProgressResponse(BaseModel):
    ticker: str
    steps: List[PipelineStep]
    metrics: ExecutionMetrics
    status: str = Field(..., pattern="^(running|completed|failed)$")
    timestamp: str