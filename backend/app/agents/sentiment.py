import os
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "0"
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"

import asyncio
import logging
import re
from typing import Dict, Any, List, Optional
from transformers import pipeline
from ..config import settings

logger = logging.getLogger(__name__)
_finbert_pipeline: Optional[pipeline] = None
_model_load_error: Optional[Exception] = None

def load_finbert_on_startup():
    global _finbert_pipeline, _model_load_error
    if _finbert_pipeline is not None or _model_load_error is not None:
        return
    try:
        _finbert_pipeline = pipeline(
            "sentiment-analysis",
            model=settings.FINBERT_MODEL,
            device=-1,
            return_all_scores=True,
            framework="pt",
            truncation=True,
            max_length=512
        )
        print(f"[OPENCLAW] FinBERT model loaded on CPU", flush=True)
    except Exception as e:
        _model_load_error = e
        print(f"[OPENCLAW] FinBERT load failed: {str(e)}", flush=True)

class SentimentAgent:
    def __init__(self):
        self.positive_keywords = ["gain", "rise", "beat", "strong", "bullish", "upgrade", "profit", "surge", "record", "growth", "outperform", "exceed", "rally", "optimistic"]
        self.negative_keywords = ["loss", "fall", "miss", "weak", "bearish", "downgrade", "risk", "drop", "slump", "decline", "underperform", "concern", "crash", "volatile"]

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        news_items = data.get("news", [])
        if not news_items:
            print("[OPENCLAW] SENTIMENT: No news items, returning neutral", flush=True)
            return {"score": 0.0, "label": "neutral", "article_count": 0, "fallback_used": True}

        global _finbert_pipeline, _model_load_error
        if _finbert_pipeline is not None and _model_load_error is None:
            try:
                print(f"[OPENCLAW] SENTIMENT: Running FinBERT on {min(len(news_items), 5)} articles...", flush=True)
                return await asyncio.to_thread(self._run_finbert, news_items[:5])
            except Exception as e:
                print(f"[OPENCLAW] SENTIMENT: Inference error: {str(e)}", flush=True)
                return self._rule_based_fallback(news_items)
        else:
            print("[OPENCLAW] SENTIMENT: Using rule-based fallback", flush=True)
            return self._rule_based_fallback(news_items)

    def _run_finbert(self, news_items: List[Dict]) -> Dict[str, Any]:
        texts = [f"{item['headline']} {item.get('content', '')}" for item in news_items]
        results = _finbert_pipeline(texts)
        scores = []
        for res in results:
            label_map = {r["label"].lower(): r["score"] for r in res}
            score = label_map.get("positive", 0.0) - label_map.get("negative", 0.0)
            scores.append(score)
        avg_score = sum(scores) / len(scores) if scores else 0.0
        threshold = 0.05 if settings.DEMO_MODE else 0.1
        label = "positive" if avg_score > threshold else ("negative" if avg_score < -threshold else "neutral")
        print(f"[OPENCLAW] SENTIMENT: Score: {avg_score:.3f} | Label: {label}", flush=True)
        return {"score": round(avg_score, 3), "label": label, "article_count": len(scores), "breakdown": scores, "fallback_used": False}

    def _rule_based_fallback(self, news_items: List[Dict]) -> Dict[str, Any]:
        score = 0
        for item in news_items:
            text = f"{item.get('headline', '')} {item.get('content', '')}".lower()
            clean_text = re.sub(r'[^a-z\s]', '', text)
            words = clean_text.split()
            score += sum(1 for kw in self.positive_keywords if kw in words)
            score -= sum(1 for kw in self.negative_keywords if kw in words)
        normalized = max(-1.0, min(1.0, score / max(len(news_items), 1)))
        threshold = 0.05 if settings.DEMO_MODE else 0.1
        label = "positive" if normalized > threshold else ("negative" if normalized < -threshold else "neutral")
        print(f"[OPENCLAW] SENTIMENT: Fallback Score: {normalized:.3f} | Label: {label}", flush=True)
        return {"score": round(normalized, 3), "label": label, "article_count": len(news_items), "breakdown": [normalized] * len(news_items), "fallback_used": True}