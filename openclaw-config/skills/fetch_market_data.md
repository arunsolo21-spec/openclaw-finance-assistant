---
name: fetch_market_data
description: Retrieves real-time financial news and market pricing data for a specified ticker.
agent: news_collector
version: "1.0"
---

# Skill: Fetch Market Data

## Purpose
Ingests external financial data via NewsAPI and yfinance to establish the baseline dataset for analysis.

## Inputs
- `ticker` (string, required): Stock symbol (e.g., AAPL, TSLA)
- `days` (int, optional, default: 3): Lookback window for news articles
- `max_articles` (int, optional, default: 10): Maximum news items to fetch

## Outputs
{
  "news": [{"headline": "...", "source": "...", "published_at": "...", "content": "..."}],
  "market": {"ticker": "...", "current_price": 0.0, "historical_prices": [], "volatility_1d": 0.0, "avg_volume": 0, "trend": "up/down"}
}

## Execution Steps
1. Validate `ticker` format (1-5 uppercase letters)
2. Query NewsAPI with `q=ticker`, `sortBy=publishedAt`, `language=en`
3. Parse and normalize article metadata
4. Fetch historical price data via yfinance (`period=1mo`, `interval=1d`)
5. Compute basic metrics: current price, 1-day volatility, average volume, trend direction
6. Return structured JSON payload

## Error Handling
- If NewsAPI key is missing or rate-limited: return fallback news object
- If yfinance fails: log warning, return empty market structure with null metrics
- Timeout: 15 seconds