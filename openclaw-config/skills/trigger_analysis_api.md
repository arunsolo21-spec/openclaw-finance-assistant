---
name: trigger_analysis_api
description: Calls the FastAPI backend to run the full financial AI pipeline.
version: "1.0"
type: http
---

# Skill: Trigger Backend Analysis

## Purpose
Executes the complete multi-agent pipeline by sending a ticker to the FastAPI `/analyze` endpoint and returning structured financial insights.

## Inputs
- `ticker` (string, required): Stock symbol (e.g., AAPL, TSLA, MSFT)

## Execution
1. Validate `ticker` format (1-5 uppercase letters, optional dot suffix)
2. Send POST request to `http://localhost:8000/api/v1/analyze`
3. Payload: `{"ticker": "<ticker>"}`
4. Headers: `Content-Type: application/json`
5. Wait for response (timeout: 60s)

## Expected Output
```json
{
  "ticker": "string",
  "sentiment_score": float,
  "sentiment_label": "positive|negative|neutral",
  "impact_level": "low|medium|high",
  "decision": "BUY|SELL|HOLD|WATCH",
  "confidence": float,
  "summary": "string",
  "pipeline_status": "completed|partial",
  "latest_headline": "string|null",
  "analysis_timestamp": "ISO8601"
}