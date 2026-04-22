import asyncio
import logging
from fastapi import APIRouter, status, Query
from pydantic import ValidationError
from ..orchestration.pipeline_runner import PipelineRunner
from ..models.request_schema import AnalyzeRequest
from ..models.response_schemas import AnalysisResponse
from ..core.exceptions import PipelineException
from ..core.security import validate_ticker
from ..config import settings
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_200_OK)
async def analyze_ticker(request: AnalyzeRequest, debug: bool = Query(default=False), force_decision: bool = Query(default=False)):
    request_id = id(request)
    try:
        validated_ticker = validate_ticker(request.ticker)
    except Exception:
        return _build_fallback("INVALID_TICKER", "Invalid ticker format")

    try:
        runner = PipelineRunner(debug=debug, force_decision=force_decision, force_refresh=request.force_refresh)
        result = await asyncio.wait_for(runner.execute(validated_ticker), timeout=settings.REQUEST_TIMEOUT)
        if debug and "_debug" in result:
            return result
        return AnalysisResponse(**{k: v for k, v in result.items() if k != "_debug"})
    except asyncio.TimeoutError:
        logger.warning(f"[{request_id}] Pipeline timeout for {validated_ticker}")
        return _build_fallback("TIMEOUT", "Analysis exceeded time limit", status_code=504)
    except ValidationError as e:
        logger.error(f"[{request_id}] Response validation failed: {e}")
        return _build_fallback("RESPONSE_SCHEMA_ERROR", "Internal formatting mismatch")
    except PipelineException as e:
        return _build_fallback(e.code, e.message, status_code=e.status)
    except Exception as e:
        logger.exception(f"[{request_id}] Unexpected failure")
        return _build_fallback("INTERNAL_ERROR", "Service unavailable")

def _build_fallback(error_code: str, message: str, status_code: int = 500) -> AnalysisResponse:
    return AnalysisResponse(
        ticker="UNKNOWN",
        sentiment_score=0.0,
        sentiment_label="neutral",
        impact_level="low",
        decision="WATCH",
        confidence=0.5,
        summary=f"Analysis paused: {message}",
        headline=None,
        pipeline_status="partial",
        steps=[],
        metrics={"total_duration_ms": 0, "news_fetched": 0, "sentiment_articles_processed": 0, "market_data_source": "none", "llm_calls_made": 0, "fallback_triggered": True, "cache_hit": False},
        analysis_timestamp=datetime.now(timezone.utc).isoformat()
    )

@router.get("/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}