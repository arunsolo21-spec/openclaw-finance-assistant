import logging
from typing import Dict, Any
from ..config import settings

logger = logging.getLogger(__name__)

class CorrelationAgent:
    VOLATILITY_NORMALIZER = 0.015
    MIN_ARTICLES_FOR_CONFIDENCE = 3
    SENTIMENT_IMPACT_MULTIPLIER = 1.0
    IMPACT_HIGH = 0.20
    IMPACT_MEDIUM = 0.08

    async def calculate(self, market_data: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        sentiment_score = context.get("sentiment_score", 0.0)
        article_count = context.get("article_count", 0)
        raw_volatility = market_data.get("volatility_1d", 0.0)
        is_fallback = market_data.get("is_fallback", False)

        if settings.DEMO_MODE and raw_volatility == 0.0:
            raw_volatility = 0.02

        normalized_vol = min(raw_volatility / self.VOLATILITY_NORMALIZER, 1.0) if raw_volatility > 0 else 0.0
        sentiment_strength = abs(sentiment_score)
        article_factor = min(1.0, article_count / self.MIN_ARTICLES_FOR_CONFIDENCE) if article_count >= 3 else 0.3

        base_correlation = sentiment_strength * article_factor
        volatility_penalty = 1.0 + (normalized_vol * 0.3)
        correlation_strength = (base_correlation * self.SENTIMENT_IMPACT_MULTIPLIER) / volatility_penalty

        if is_fallback:
            correlation_strength *= 0.5

        correlation_strength = max(0.0, min(1.0, correlation_strength))

        if correlation_strength >= self.IMPACT_HIGH:
            impact_level = "high"
        elif correlation_strength >= self.IMPACT_MEDIUM:
            impact_level = "medium"
        else:
            impact_level = "low"

        confidence = min(0.95, correlation_strength * 1.5 * article_factor)
        volatility_adjusted = sentiment_score * (1.0 - normalized_vol * 0.3)

        print(f"[OPENCLAW] CORRELATION: Impact: {impact_level} | Strength: {correlation_strength:.3f}", flush=True)
        return {
            "impact_level": impact_level,
            "confidence": round(confidence, 3),
            "price_movement_correlation": round(correlation_strength, 3),
            "volatility_adjusted_score": round(volatility_adjusted, 3),
            "normalized_volatility": round(normalized_vol, 3),
            "article_count": article_count
        }