---
name: analyze_sentiment
description: Evaluates financial news sentiment using transformer-based scoring.
agent: sentiment_analyzer
version: "1.0"
---

# Skill: Analyze Sentiment

## Purpose
Applies FinBERT (or fallback LLM) to classify news headlines and content as positive, negative, or neutral.

## Inputs
- `news_items` (array, required): List of article objects with `headline` and `content` fields

## Outputs
{
  "score": 0.0,
  "label": "positive|negative|neutral",
  "article_count": 0,
  "breakdown": [0.0, ...]
}

## Execution Steps
1. Concatenate `headline` + `content` for each article
2. Load FinBERT sentiment pipeline (device: CPU/GPU auto-detect)
3. Run inference on up to 5 articles (performance optimization)
4. Compute aggregate score: `mean(positive_score - negative_score)`
5. Classify label: `>0.1` positive, `<-0.1` negative, else neutral
6. Return normalized JSON with per-article breakdown

## Error Handling
- Model load failure: switch to rule-based keyword scoring fallback
- Empty input: return neutral default with zero count
- Timeout: 20 seconds