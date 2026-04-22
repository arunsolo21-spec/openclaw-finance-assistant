import asyncio
import json
import logging
import sys
from typing import Dict, Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"
TIMEOUT_SECONDS = 30
MAX_RETRIES = 3

@retry(stop=stop_after_attempt(MAX_RETRIES), wait=wait_exponential(multiplier=1, min=2, max=10))
async def call_ollama(prompt: str, system_prompt: str = "Respond only with valid JSON.") -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "format": "json"
        }
        response = await client.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        return response.json()

def validate_json_response(content: str) -> bool:
    try:
        parsed = json.loads(content.strip())
        return isinstance(parsed, dict)
    except (json.JSONDecodeError, TypeError):
        return False

async def test_basic_json() -> bool:
    try:
        result = await call_ollama('Return JSON: {"test": 123}')
        content = result.get("message", {}).get("content", "")
        if not validate_json_response(content):
            logger.error("Response is not valid JSON")
            return False
        logger.info("✅ Basic JSON test passed")
        return True
    except Exception as e:
        logger.error(f"❌ Basic JSON test failed: {e}")
        return False

async def test_schema_compliance() -> bool:
    prompt = '''Return JSON with keys: signal, confidence, reasoning.
signal must be BUY, SELL, HOLD, or WATCH.
confidence must be 0.0 to 1.0.'''
    try:
        result = await call_ollama(prompt)
        content = result.get("message", {}).get("content", "")
        parsed = json.loads(content.strip())
        
        required_keys = {"signal", "confidence", "reasoning"}
        if not required_keys.issubset(parsed.keys()):
            logger.error(f"Missing keys: {required_keys - parsed.keys()}")
            return False
        
        if parsed["signal"] not in ["BUY", "SELL", "HOLD", "WATCH"]:
            logger.error(f"Invalid signal: {parsed['signal']}")
            return False
        
        if not (0.0 <= float(parsed["confidence"]) <= 1.0):
            logger.error(f"Invalid confidence: {parsed['confidence']}")
            return False
        
        logger.info("✅ Schema compliance test passed")
        return True
    except Exception as e:
        logger.error(f"❌ Schema compliance test failed: {e}")
        return False

async def main():
    logger.info(f"Testing Ollama at {OLLAMA_URL} with model {OLLAMA_MODEL}")
    
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            health = await client.get("http://localhost:11434/api/tags")
            if health.status_code != 200:
                logger.error("❌ Ollama server not responding")
                sys.exit(1)
            logger.info("✅ Ollama server is running")
    except Exception as e:
        logger.error(f"❌ Cannot connect to Ollama: {e}")
        sys.exit(1)
    
    results = []
    results.append(await test_basic_json())
    results.append(await test_schema_compliance())
    
    passed = sum(results)
    total = len(results)
    
    logger.info(f"\n{'='*50}")
    logger.info(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Ollama is ready for production.")
        sys.exit(0)
    else:
        logger.error("⚠️  Some tests failed. Check Ollama configuration.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())