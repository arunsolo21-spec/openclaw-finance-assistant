import asyncio
import logging
import time
import sys
from datetime import datetime, timezone
from typing import Dict, Any
from ..core.exceptions import PipelineException
from ..agents.collector import CollectorAgent
from ..agents.sentiment import SentimentAgent
from ..agents.correlation import CorrelationAgent
from ..agents.decision import DecisionAgent
from ..agents.reporter import ReporterAgent
from ..storage.cache import CacheManager
from ..config import settings
from ..core.progress_tracker import ProgressTracker
from ..services.observability import ObservabilityService, Colors

class PipelineRunner:
    def __init__(self, debug: bool = False, force_decision: bool = False, force_refresh: bool = False):
        self.collector = CollectorAgent()
        self.sentiment = SentimentAgent()
        self.correlation = CorrelationAgent()
        self.decision = DecisionAgent()
        self.reporter = ReporterAgent()
        self.cache = CacheManager() if settings.ENABLE_CACHE else None
        self.logger = logging.getLogger(__name__)
        self.context: Dict[str, Any] = {}
        self.debug = debug
        self.force_decision = force_decision
        self.force_refresh = force_refresh

    async def execute(self, ticker: str) -> Dict[str, Any]:
        tracker = ProgressTracker(ticker)
        obs = ObservabilityService(tracker, debug=self.debug)
        start_ts = time.time()

        await tracker.add_step(1, "data_collection")
        await tracker.add_step(2, "sentiment_analysis")
        await tracker.add_step(3, "correlation_engine")
        await tracker.add_step(4, "decision_agent")
        await tracker.add_step(5, "reporter_agent")

        print(f"\n{Colors.BOLD}OpenClaw{Colors.RESET} {Colors.DIM}·{Colors.RESET} Pipeline started for {Colors.CYAN}{ticker}{Colors.RESET}", flush=True)
        print(f"{Colors.DIM}{datetime.now(timezone.utc).strftime('%H:%M:%S')}{Colors.RESET}", flush=True)

        if self.cache and not self.force_refresh:
            cached = await self.cache.get(ticker)
            if cached:
                obs.update_metric("cache_hit", True)
                tracker.metrics = cached.get("metrics", tracker.metrics)
                tracker.status = "completed"
                for i in range(1, 6):
                    await tracker.complete_step(i, "cached")
                cached["pipeline_status"] = "completed"
                cached["analysis_timestamp"] = datetime.now(timezone.utc).isoformat()
                print(f"{Colors.GREEN}  ✓{Colors.RESET} {Colors.DIM}Cache hit · returning stored analysis{Colors.RESET}", flush=True)
                return cached

        try:
            await obs.log_step_start(1, "data_collection")
            data = await self._safe_call("collector", self.collector.fetch, ticker)
            news_data = data.get("news", [])
            market_data = data.get("market", {})
            obs.update_metric("news_fetched", len(news_data))
            obs.update_metric("market_data_source", market_data.get("data_source", "fallback"))
            latest_headline = (news_data[0] if news_data else {}).get("headline", f"{ticker} market update")
            self.context["latest_headline"] = latest_headline
            await obs.log_step_success(1, "data_collection", f"{len(news_data)} articles, {market_data.get('data_source', 'mock')}")

            await obs.log_step_start(2, "sentiment_analysis")
            if not news_data:
                self.context["sentiment_score"] = 0.0
                self.context["sentiment_label"] = "neutral"
                self.context["article_count"] = 0
                await obs.log_step_skip(2, "sentiment_analysis", "no news")
            else:
                sent_res = await self._safe_call("sentiment", self.sentiment.analyze, {"news": news_data})
                self.context["sentiment_score"] = sent_res.get("score", 0.0)
                self.context["sentiment_label"] = sent_res.get("label", "neutral")
                self.context["article_count"] = sent_res.get("article_count", 0)
                obs.update_metric("sentiment_articles_processed", self.context["article_count"])
                await obs.log_step_success(2, "sentiment_analysis", f"{self.context['sentiment_score']:+.3f} ({self.context['sentiment_label']})")

            await obs.log_step_start(3, "correlation_engine")
            corr_res = await self._safe_call("correlation", self.correlation.calculate, market_data, self.context)
            self.context["impact_level"] = corr_res.get("impact_level", "low")
            self.context["correlation_confidence"] = corr_res.get("confidence", 0.5)
            self.context["volatility_adjusted"] = corr_res.get("volatility_adjusted_score", 0.0)
            self.context["price_movement_correlation"] = corr_res.get("price_movement_correlation", 0.0)
            await obs.log_step_success(3, "correlation_engine", f"impact {self.context['impact_level']} · corr {self.context['price_movement_correlation']:.3f}")

            await obs.log_step_start(4, "decision_agent")
            dec_res = await self._safe_call("decision", self.decision.evaluate, ticker, self.context, self.context)
            self.context["decision"] = dec_res.get("signal", "WATCH")
            self.context["confidence"] = dec_res.get("confidence", 0.5)
            self.context["reasoning"] = dec_res.get("reasoning", "")
            self.context["risk_level"] = dec_res.get("risk_level", "MEDIUM")
            obs.update_metric("llm_calls_made", 1 if self.context["impact_level"] in ("medium", "high") else 0)
            await obs.log_step_success(4, "decision_agent", f"{self.context['decision']} · {self.context['confidence']:.0%}")

            await obs.log_step_start(5, "reporter_agent")
            decision_data = {
                "decision": self.context["decision"],
                "confidence": self.context["confidence"],
                "reasoning": self.context["reasoning"],
                "risk_level": self.context.get("risk_level", "LOW")
            }
            correlation_data = {
                "impact_level": self.context["impact_level"],
                "confidence": self.context.get("correlation_confidence", 0.5),
                "volatility_adjusted_score": self.context.get("volatility_adjusted", 0.0)
            }
            sentiment_data = {
                "score": self.context["sentiment_score"],
                "label": self.context["sentiment_label"],
                "article_count": self.context.get("article_count", 0)
            }
            report_res = await self._safe_call(
                "reporter", self.reporter.generate, ticker, decision_data, correlation_data, sentiment_data, self.context.get("latest_headline", "")
            )
            self.context["summary"] = report_res.get("summary", "")
            self.context["headline"] = report_res.get("headline", "")
            await obs.log_step_success(5, "reporter_agent", "report ready")

            tracker.status = "completed"
            elapsed_ms = round((time.time() - start_ts) * 1000, 2)
            tracker.metrics.total_duration_ms = elapsed_ms

            result = {
                "ticker": ticker,
                "sentiment_score": self.context["sentiment_score"],
                "sentiment_label": self.context["sentiment_label"],
                "impact_level": self.context["impact_level"],
                "decision": self.context["decision"],
                "confidence": self.context["confidence"],
                "summary": self.context["summary"],
                "headline": self.context.get("headline"),
                "historical_prices": market_data.get("historical_prices", []),
                "price_movement_correlation": self.context.get("price_movement_correlation"),
                "volatility_adjusted_score": self.context.get("volatility_adjusted"),
                "risk_level": self.context.get("risk_level", "MEDIUM"),
                "pipeline_status": "completed",
                "steps": [s.model_dump() for s in tracker.steps],
                "metrics": tracker.get_metrics(),
                "analysis_timestamp": datetime.now(timezone.utc).isoformat()
            }

            if self.debug:
                result["_debug"] = {
                    "sentiment_breakdown": self.context.get("sentiment_breakdown", []),
                    "correlation_inputs": {
                        "sentiment_score": self.context["sentiment_score"],
                        "volatility": market_data.get("volatility_1d", 0.0),
                        "article_count": self.context["article_count"],
                        "formula_result": corr_res.get("price_movement_correlation", 0.0)
                    },
                    "decision_prompt_preview": "LLM prompt sent (truncated)",
                    "context_snapshot": {k: v for k, v in self.context.items() if k in ["latest_headline", "impact_level", "risk_level"]}
                }

            if self.cache:
                await self.cache.set(ticker, result, ttl=settings.CACHE_TTL_SECONDS)

            signal_color = Colors.GREEN if self.context['decision'] == 'BUY' else (Colors.YELLOW if self.context['decision'] == 'WATCH' else Colors.RED)
            print(f"{Colors.BOLD}OpenClaw{Colors.RESET} {Colors.DIM}·{Colors.RESET} Completed in {Colors.CYAN}{elapsed_ms:.0f}ms{Colors.RESET} {Colors.DIM}·{Colors.RESET} Signal: {signal_color}{self.context['decision']}{Colors.RESET} {Colors.DIM}({self.context['confidence']:.0%}){Colors.RESET}", flush=True)

            if settings.CLI_DISPLAY and sys.stdout.isatty():
                try:
                    from ..cli_display import display_analysis_result
                    display_analysis_result(result)
                except ImportError:
                    pass

            return result

        except Exception as e:
            tracker.status = "failed"
            self.logger.exception("Pipeline execution failed")
            raise PipelineException(str(e), "PIPELINE_RUNTIME_ERROR", 500)

    async def _safe_call(self, step_name: str, func, *args):
        try:
            result = func(*args)
            if asyncio.iscoroutine(result):
                return await result
            return result
        except Exception as e:
            self.logger.warning(f"Step '{step_name}' failed: {e}, using fallback")
            if step_name == "collector":
                return {"news": [], "ticker": args[0], "market": {"volatility_1d": 0.0, "current_price": 0.0, "trend": "neutral", "data_source": "fallback", "is_fallback": True, "historical_prices": []}}
            if step_name == "sentiment":
                return {"score": 0.0, "label": "neutral", "article_count": 0}
            if step_name == "correlation":
                return {"impact_level": "low", "confidence": 0.5, "price_movement_correlation": 0.0, "volatility_adjusted_score": 0.0}
            if step_name == "decision":
                return {"signal": "WATCH", "confidence": 0.5, "reasoning": "Fallback evaluation", "risk_level": "MEDIUM"}
            if step_name == "reporter":
                return {"summary": "Analysis completed with fallback data.", "headline": "Market update"}
            return {}