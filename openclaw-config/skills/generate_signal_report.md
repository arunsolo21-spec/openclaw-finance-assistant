---
name: generate_signal_report
description: Produces actionable trading signals and human-readable summaries via LLM.
agent: decision_agent
version: "1.0"
---

# Skill: Generate Signal Report

## Purpose
Synthesizes sentiment, correlation, and market context into a clear BUY/SELL/HOLD/WATCH recommendation with reasoning.

## Inputs
- `ticker` (string, required)
- `decision` (object, required): LLM signal evaluation context
- `correlation` (object, required): Impact metrics
- `sentiment` (object, required): Aggregated sentiment data

## Outputs
{
  "signal": "BUY|SELL|HOLD|WATCH",
  "confidence": 0.0,
  "reasoning": "string",
  "summary": "string"
}

## Execution Steps
1. Construct structured prompt with ticker, sentiment label/score, impact level, and volatility metrics
2. Route to Ollama (primary) or OpenAI (fallback) with strict JSON formatting
3. Validate signal against allowed enum: BUY, SELL, HOLD, WATCH
4. Clamp confidence to [0.0, 1.0]
5. Generate 3-4 sentence professional summary
6. Return finalized JSON payload

## Error Handling
- Invalid LLM response: fallback to rule-based signal mapping
- API failure: return WATCH with 0.5 confidence and static summary
- Timeout: 25 seconds