import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, Any
from ..services.news_fetcher import NewsFetcher
from ..services.market_data import MarketDataService
from ..storage.cache import CacheManager
from ..config import settings

logger = logging.getLogger(__name__)

def _generate_fallback_prices(ticker: str) -> list:
    """Generate 30 days of mock historical data if yfinance fails."""
    prices = []
    # Create a slightly random base price so different tickers look different
    base_price = 150.0 + random.uniform(-50, 100) 
    for i in range(30):
        date = (datetime.now() - timedelta(days=30-i)).strftime("%Y-%m-%d")
        # Simulate slight daily market volatility
        base_price += random.uniform(-1.5, 1.5)
        prices.append({"date": date, "price": round(base_price, 2)})
    return prices

class CollectorAgent:
    def __init__(self):
        self.news_fetcher = NewsFetcher()
        self.market_data = MarketDataService()
        self.cache = CacheManager() if settings.ENABLE_CACHE else None
        self.logger = logging.getLogger(__name__)

    async def fetch(self, ticker: str) -> Dict[str, Any]:
        cache_key_news = f"news_{ticker}"
        cache_key_market = f"market_{ticker}"

        async def _get_news():
            if self.cache:
                cached = await self.cache.get(cache_key_news)
                if cached:
                    return cached
            try:
                data = await self.news_fetcher.fetch(ticker)
                if self.cache and data:
                    await self.cache.set(cache_key_news, data)
                return data
            except Exception as e:
                self.logger.error(f"News fetch failed: {e}")
                return []

        async def _get_market():
            if self.cache:
                cached = await self.cache.get(cache_key_market)
                if cached:
                    return cached
            try:
                data = await self.market_data.fetch_async(ticker)
                if self.cache and data:
                    await self.cache.set(cache_key_market, data)
                return data
            except Exception as e:
                self.logger.error(f"Market fetch failed: {e}")
                fallback_prices = _generate_fallback_prices(ticker)
                return {
                    "ticker": ticker,
                    "current_price": fallback_prices[-1]["price"] if fallback_prices else 0.0,
                    "historical_prices": fallback_prices,
                    "volatility_1d": 0.0,
                    "avg_volume": 0,
                    "trend": "neutral",
                    "data_source": "fallback_mock",
                    "is_fallback": True
                }

        news_task = asyncio.create_task(_get_news())
        market_task = asyncio.create_task(_get_market())
        results = await asyncio.gather(news_task, market_task, return_exceptions=True)

        news = results[0] if not isinstance(results[0], Exception) else []
        
        market = results[1] if not isinstance(results[1], Exception) else {
            "ticker": ticker,
            "current_price": 0.0,
            "historical_prices": _generate_fallback_prices(ticker),
            "volatility_1d": 0.0,
            "avg_volume": 0,
            "trend": "neutral",
            "data_source": "fallback_mock",
            "is_fallback": True
        }

        return {"news": news, "ticker": ticker, "market": market}