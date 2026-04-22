import asyncio
import logging
from typing import Dict, Any
from ..services.ai_gateway import AIGateway
from ..utils.formatters import normalize_confidence
from ..config import settings

logger = logging.getLogger(__name__)

class DecisionAgent:
    LLM_TIMEOUT = 10

    def __init__(self):
        self.gateway = AIGateway()

    async def evaluate(self, ticker: str, correlation: Dict[str, Any], sentiment: Dict[str, Any]) -> Dict[str, Any]:
        impact_level = correlation.get("impact_level", "low")

        sentiment_score = float(
            sentiment.get("sentiment_score", sentiment.get("score", 0.0))
        )

        sentiment_label = sentiment.get(
            "sentiment_label", sentiment.get("label", "neutral")
        )

        volatility_adj = correlation.get("volatility_adjusted_score", 0.0)
        article_count = sentiment.get("article_count", 0)

        signal, reasoning, risk_level = self._apply_hard_constraints(
            sentiment_score, impact_level, sentiment_label, article_count
        )

        base_confidence = 0.4
        sentiment_boost = abs(sentiment_score) * 0.4
        impact_boost = 0.2 if impact_level == "high" else (0.1 if impact_level == "medium" else 0.0)
        agreement_boost = 0.1 if (
            (sentiment_score > 0 and signal == "BUY") or
            (sentiment_score < 0 and signal == "SELL")
        ) else 0.0
        article_boost = min(0.1, article_count / 10) if article_count >= 3 else -0.1

        confidence = normalize_confidence(
            base_confidence + sentiment_boost + impact_boost + agreement_boost + article_boost
        )

        if article_count < 3:
            signal = "WATCH"
            reasoning = f"Insufficient data ({article_count} articles)."
            confidence = max(0.25, confidence * 0.7)
            risk_level = "HIGH"

        should_call_llm = (
            impact_level in ("medium", "high")
            and abs(sentiment_score) > 0.25
            and article_count >= 3
            and not settings.DEMO_MODE
        )

        if should_call_llm:
            llm_signal, llm_reasoning, llm_risk = await self._call_llm(
                ticker, sentiment_score, sentiment_label, impact_level, volatility_adj
            )

            if llm_signal and self._is_consistent(llm_signal, sentiment_score):
                if signal == "WATCH":
                    signal = llm_signal
                    reasoning = llm_reasoning
                    risk_level = llm_risk

                confidence = min(0.95, confidence * 1.15)

        return {
            "signal": signal,
            "decision": signal,
            "confidence": normalize_confidence(confidence),
            "reasoning": reasoning,
            "risk_level": risk_level,
            "ticker": ticker
        }

    def _apply_hard_constraints(self, score: float, impact: str, label: str, article_count: int):
        if article_count < 3:
            return "WATCH", f"Insufficient data ({article_count} articles).", "HIGH"

        if score >= 0.25 and impact in ("medium", "high"):
            return "BUY", f"Strong {label} sentiment ({score:+.3f}) with {impact} impact.", "LOW"

        if score <= -0.25 and impact in ("medium", "high"):
            return "SELL", f"Strong {label} sentiment ({score:+.3f}) with {impact} impact.", "HIGH"

        if 0.10 <= score < 0.25:
            return "HOLD", f"Moderate positive sentiment ({score:+.3f}), waiting confirmation.", "LOW"

        if -0.25 < score <= -0.10:
            return "SELL" if impact != "low" else "WATCH", f"Moderate negative sentiment ({score:+.3f}) with {impact} impact.", "MEDIUM"

        return "WATCH", f"{label.capitalize()} sentiment ({score:+.3f}) with {impact} impact.", "LOW"

    async def _call_llm(self, ticker: str, score: float, label: str, impact: str, vol_adj: float):
        prompt = f"""Return ONLY valid JSON: {{"signal": "BUY/SELL/HOLD/WATCH", "reasoning": "<20 words", "risk_level": "LOW/MEDIUM/HIGH"}}
Ticker: {ticker} | Sentiment: {label} ({score:+.3f}) | Impact: {impact} | VolAdj: {vol_adj:.3f}
Rules: Positive + high impact → BUY. Negative + high impact → SELL. Never BUY on negative. Be consistent."""
        try:
            resp = await asyncio.wait_for(
                self.gateway.generate_json(prompt, "Return ONLY valid JSON."),
                timeout=self.LLM_TIMEOUT
            )
            signal = self._validate_signal(resp.get("signal"))
            reasoning = str(resp.get("reasoning", ""))
            risk = self._validate_risk(resp.get("risk_level", "MEDIUM"))
            return signal, reasoning, risk
        except Exception:
            return None, "", "MEDIUM"

    def _is_consistent(self, signal: str, score: float) -> bool:
        if score < -0.1 and signal == "BUY":
            return False
        if score > 0.1 and signal == "SELL":
            return False
        return True

    def _validate_signal(self, signal: Any) -> str:
        if not isinstance(signal, str):
            return "WATCH"
        clean = signal.strip().upper()
        return clean if clean in ["BUY", "SELL", "HOLD", "WATCH"] else "WATCH"

    def _validate_risk(self, risk: Any) -> str:
        if not isinstance(risk, str):
            return "MEDIUM"
        clean = risk.strip().upper()
        return clean if clean in ["LOW", "MEDIUM", "HIGH"] else "MEDIUM"