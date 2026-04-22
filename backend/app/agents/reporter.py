# backend/app/agents/reporter.py

import logging
from datetime import datetime, timezone
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ReporterAgent:
    async def generate(self, ticker: str, decision: Dict[str, Any], correlation: Dict[str, Any], sentiment: Dict[str, Any], latest_headline: str = "") -> Dict[str, Any]:
        score = float(sentiment.get("score", 0.0))
        label = sentiment.get("label", "neutral")
        impact = correlation.get("impact_level", "low")
        signal = decision.get("decision", "WATCH")
        confidence = float(decision.get("confidence", 0.5))

        reasoning = f"{label.capitalize()} sentiment ({score:+.3f}) with {impact} impact."

        headline = latest_headline or f"{ticker} market update"

        if score > 0.25:
            summary = f"{ticker} exhibits strong bullish momentum with {label} sentiment ({score:+.3f}) and {impact} market impact. The system recommends {signal} with {confidence:.0%} confidence. {reasoning}"
        elif score > 0.10:
            summary = f"{ticker} shows moderate bullish signals with {label} sentiment ({score:+.3f}) and {impact} impact. Recommendation: {signal} ({confidence:.0%} confidence). {reasoning}"
        elif score < -0.25:
            summary = f"{ticker} displays significant bearish pressure with {label} sentiment ({score:+.3f}) and {impact} impact. The analysis suggests {signal} at {confidence:.0%} confidence. {reasoning}"
        elif score < -0.10:
            summary = f"{ticker} indicates bearish tendencies with {label} sentiment ({score:+.3f}) and {impact} impact. Signal: {signal} ({confidence:.0%} confidence). {reasoning}"
        else:
            summary = f"{ticker} remains neutral with {label} sentiment ({score:+.3f}) and {impact} impact. The pipeline outputs {signal} ({confidence:.0%} confidence). {reasoning}"

        return {
            "headline": headline,
            "summary": summary,
            "analysis_timestamp": datetime.now(timezone.utc).isoformat()
        }