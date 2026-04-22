import random
import asyncio
import logging
from typing import Dict, Any
from ..config import settings

logger = logging.getLogger(__name__)
MAX_HISTORICAL_RECORDS = 14

class MarketDataService:
    def __init__(self):
        self.timeout = settings.YFINANCE_TIMEOUT

    async def fetch_async(self, ticker: str, period: str = "1mo", interval: str = "1d") -> Dict[str, Any]:
        print(f"[OPENCLAW] MARKET: Fetching price data for {ticker}...", flush=True)
        try:
            loop = asyncio.get_running_loop()
            data = await loop.run_in_executor(None, self._fetch_sync, ticker, period, interval)
            print(f"[OPENCLAW] MARKET: Successfully retrieved {data['data_source']} data", flush=True)
            return data
        except Exception as e:
            print(f"[OPENCLAW] MARKET: Fetch failed: {str(e)}", flush=True)
            return self._generate_fallback_data(ticker)

    def _fetch_sync(self, ticker: str, period: str, interval: str) -> Dict[str, Any]:
        import yfinance as yf
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period, interval=interval, timeout=self.timeout)
        if hist.empty or "Close" not in hist.columns:
            print("[OPENCLAW] MARKET: Empty yfinance response", flush=True)
            return self._generate_fallback_data(ticker)
        current_price = float(hist["Close"].iloc[-1])
        price_change = hist["Close"].pct_change().dropna()
        volatility = float(price_change.std()) if len(price_change) > 1 else 0.01
        avg_volume = float(hist["Volume"].mean()) if "Volume" in hist.columns else 1_000_000
        trend = "up" if current_price > float(hist["Close"].iloc[0]) else "down"
        historical_records = hist[["Open", "High", "Low", "Close", "Volume"]].tail(MAX_HISTORICAL_RECORDS).to_dict(orient="records")
        return {
            "ticker": ticker,
            "current_price": round(current_price, 2),
            "historical_prices": historical_records,
            "volatility_1d": round(volatility, 4),
            "avg_volume": int(avg_volume),
            "trend": trend,
            "data_source": "yfinance",
            "is_fallback": False
        }

    def _generate_fallback_data(self, ticker: str) -> Dict[str, Any]:
        print("[OPENCLAW] MARKET: Generating fallback dataset", flush=True)
        base_prices = {"AAPL": 175.0, "GOOGL": 140.0, "MSFT": 380.0, "TSLA": 180.0, "AMZN": 178.0, "META": 490.0, "NVDA": 880.0, "NFLX": 620.0}
        base_price = base_prices.get(ticker, 100.0 + abs(hash(ticker)) % 500)
        
        if settings.DEMO_MODE:
            volatility = random.uniform(0.015, 0.035)
            sentiment_hint = 1 if hash(ticker) % 2 == 0 else -1
            trend_direction = sentiment_hint
        else:
            volatility = 0.01 + abs(hash(ticker)) % 100 / 1000
            trend_direction = 1 if hash(ticker + "trend") % 2 == 0 else -1
        
        current_price = base_price * (1 + trend_direction * volatility * random.uniform(0.5, 2.0))
        historical = []
        price = current_price
        for _ in range(MAX_HISTORICAL_RECORDS):
            daily_change = random.gauss(0, volatility)
            price *= (1 + daily_change)
            historical.append({"Open": round(price * 0.999, 2), "High": round(price * 1.003, 2), "Low": round(price * 0.997, 2), "Close": round(price, 2), "Volume": random.randint(1_000_000, 50_000_000)})
            price *= (1 + random.gauss(0, volatility * 0.5))
        return {
            "ticker": ticker,
            "current_price": round(current_price, 2),
            "historical_prices": historical,
            "volatility_1d": round(volatility, 4),
            "avg_volume": 15_000_000,
            "trend": "up" if trend_direction > 0 else "down",
            "data_source": "fallback_mock",
            "is_fallback": True
        }