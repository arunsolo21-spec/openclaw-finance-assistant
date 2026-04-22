import time
import logging
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id
        start_time = time.time()
        print(f"[🔄] Incoming: {request.method} {request.url.path} | ID: {request_id}", flush=True)
        response = await call_next(request)
        duration = time.time() - start_time
        status_color = "✅" if response.status_code < 300 else ("⚠️" if response.status_code < 400 else "❌")
        print(f"{status_color} Response: {response.status_code} | {duration:.3f}s | ID: {request_id}", flush=True)
        response.headers["X-Request-ID"] = request_id
        return response