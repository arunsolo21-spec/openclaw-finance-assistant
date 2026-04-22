---
name: measure_price_impact
description: Calculates the statistical relationship between news sentiment and price volatility.
agent: correlation_engine
version: "1.0"
---

# Skill: Measure Price Impact

## Purpose
Determines how strongly recent sentiment correlates with actual market movement and volatility.

## Inputs
- `market_data` (object, required): Price history, volatility, trend
- `sentiment` (object, required): Aggregated sentiment score and label

## Outputs
{
  "impact": "high|medium|low",
  "confidence": 0.0,
  "price_movement_correlation": 0.0,
  "volatility_adjusted_score": 0.0
}

## Execution Steps
1. Extract `volatility_1d` and `sentiment.score`
2. If sentiment count or volatility is zero, return low impact
3. Compute correlation strength: `abs(score) / (1 + volatility * 10)`
4. Calculate confidence: `min(0.95, correlation_strength * 1.2)`
5. Derive volatility-adjusted score for downstream agents
6. Map impact tier: `>0.6` high, `>0.3` medium, else low

## Error Handling
- Missing market metrics: assume low impact, confidence 0.5
- Division/NaN handling: clamp to safe defaults
- Timeout: 10 seconds