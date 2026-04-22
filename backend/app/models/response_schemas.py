from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# ==========================================
# 1. INTERNAL BACKEND SCHEMAS (For Progress Tracker)
# ==========================================

class PipelineStep(BaseModel):
    step_id: int
    name: str
    status: str = "pending"
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    duration_ms: Optional[float] = 0.0  # <-- FIXED: Added Optional
    details: Optional[str] = None

class ExecutionMetrics(BaseModel):
    total_duration_ms: float = 0.0
    news_fetched: int = 0
    sentiment_articles_processed: int = 0
    market_data_source: str = "unknown"
    llm_calls_made: int = 0
    fallback_triggered: bool = False
    cache_hit: bool = False


# ==========================================
# 2. EXTERNAL FRONTEND SCHEMAS (For React UI)
# ==========================================

class StepSchema(BaseModel):
    step_id: int
    name: str
    status: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    duration_ms: Optional[float] = 0.0  # <-- FIXED: Added Optional
    details: Optional[str] = None

class MetricsSchema(BaseModel):
    total_duration_ms: float = 0.0
    news_fetched: int = 0
    sentiment_articles_processed: int = 0
    market_data_source: str = "unknown"
    llm_calls_made: int = 0
    fallback_triggered: bool = False
    cache_hit: bool = False

class AnalysisResponse(BaseModel):
    ticker: str
    sentiment_score: float = 0.0
    sentiment_label: str = "neutral"
    impact_level: str = "low"
    decision: str = "WATCH"
    confidence: float = 0.5
    summary: str = ""
    headline: Optional[str] = None
    
    # Frontend Chart Data
    historical_prices: Optional[List[Dict[str, Any]]] = []
    
    # Frontend Insight Cards Data
    price_movement_correlation: Optional[float] = None
    volatility_adjusted_score: Optional[float] = None
    risk_level: Optional[str] = "MEDIUM"
    
    # Frontend Pipeline Status Data
    steps: List[StepSchema] = []
    metrics: MetricsSchema = MetricsSchema()
    
    # Meta
    pipeline_status: str = "completed"
    analysis_timestamp: Optional[str] = None

    class Config:
        extra = "allow"