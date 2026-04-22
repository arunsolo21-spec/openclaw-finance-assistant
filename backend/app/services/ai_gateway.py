import httpx
import json
import time
import asyncio
import logging
from typing import Dict, Any
from ..config import settings
from ..core.exceptions import ModelInferenceError

logger = logging.getLogger(__name__)

class AIGateway:
    _ollama_health = {"last_check": 0, "available": False, "ttl": 300}

    def __init__(self):
        self.ollama_url = f"{settings.OLLAMA_BASE_URL}/api/chat"
        self.ollama_model = settings.OLLAMA_MODEL
        self.base_timeout = settings.REQUEST_TIMEOUT
        self.use_openai = bool(settings.OPENAI_API_KEY)

    def _is_ollama_available(self) -> bool:
        now = time.time()
        cache = AIGateway._ollama_health
        if now - cache["last_check"] < cache["ttl"]:
            return cache["available"]
        try:
            with httpx.Client(timeout=3) as client:
                resp = client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
                cache["available"] = resp.status_code == 200
        except Exception:
            cache["available"] = False
        cache["last_check"] = now
        return cache["available"]

    async def generate_json(self, prompt: str, system_prompt: str = "Respond only with valid JSON.") -> Dict[str, Any]:
        start_time = time.time()
        errors = []
        if self._is_ollama_available():
            print("[🔄 AI-GATEWAY] Attempting Ollama inference...", flush=True)
            try:
                timeout = min(25, self.base_timeout)
                result = await self._call_with_retry(self._call_ollama, prompt, system_prompt, timeout)
                print(f"[✅ AI-GATEWAY] Ollama success in {(time.time()-start_time)*1000:.0f}ms", flush=True)
                return result
            except Exception as e:
                errors.append(f"Ollama: {str(e)}")
                print(f"[⚠️ AI-GATEWAY] Ollama attempt failed: {str(e)}", flush=True)

        if self.use_openai and settings.OPENAI_API_KEY:
            print("[🔄 AI-GATEWAY] Attempting OpenAI inference...", flush=True)
            try:
                result = await self._call_with_retry(self._call_openai, prompt, system_prompt)
                print(f"[✅ AI-GATEWAY] OpenAI success in {(time.time()-start_time)*1000:.0f}ms", flush=True)
                return result
            except Exception as e:
                errors.append(f"OpenAI: {str(e)}")
                print(f"[⚠️ AI-GATEWAY] OpenAI attempt failed: {str(e)}", flush=True)

        if errors:
            raise ModelInferenceError("LLM inference failed: " + " | ".join(errors))
        raise ModelInferenceError("No LLM backend available.")

    async def _call_with_retry(self, func, *args, max_retries: int = 2):
        for attempt in range(max_retries + 1):
            try:
                return await func(*args)
            except Exception as e:
                if attempt == max_retries:
                    raise
                delay = 1 * (2 ** attempt)
                print(f"[⏳ AI-GATEWAY] Retry {attempt+1}/{max_retries} in {delay}s...", flush=True)
                await asyncio.sleep(delay)

    async def _call_ollama(self, prompt: str, system_prompt: str, timeout: int) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=timeout) as client:
            payload = {
                "model": self.ollama_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "format": "json"
            }
            response = await client.post(self.ollama_url, json=payload)
            response.raise_for_status()
            content = response.json().get("message", {}).get("content", "")
            return self._parse_json_strict(content)

    async def _call_openai(self, prompt: str, system_prompt: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=self.base_timeout) as client:
            headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}", "Content-Type": "application/json"}
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.2,
                "max_tokens": 300
            }
            response = await client.post("https://api.openai.com/v1/chat/completions", json=payload, headers=headers)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return self._parse_json_strict(content)

    @staticmethod
    def _parse_json_strict(text: str) -> Dict[str, Any]:
        cleaned = text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        try:
            parsed = json.loads(cleaned)
            if not isinstance(parsed, dict):
                raise ModelInferenceError("LLM returned non-object JSON")
            return parsed
        except json.JSONDecodeError as e:
            raise ModelInferenceError(f"LLM returned invalid JSON: {str(e)[:100]}...")