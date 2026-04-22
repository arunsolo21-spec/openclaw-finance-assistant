import uuid
import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from ..config import settings

logger = logging.getLogger(__name__)

class PipelineException(Exception):
    def __init__(self, message: str, code: str = "PIPELINE_ERROR", status: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status = status

class DataFetchError(PipelineException):
    def __init__(self, message: str = "Failed to fetch external data", status: int = 502):
        super().__init__(message, "DATA_FETCH_ERROR", status)

class ModelInferenceError(PipelineException):
    def __init__(self, message: str = "AI model inference failed", status: int = 503):
        super().__init__(message, "MODEL_INFERENCE_ERROR", status)

class ValidationError(PipelineException):
    def __init__(self, message: str = "Input validation failed", status: int = 422):
        super().__init__(message, "VALIDATION_ERROR", status)

async def custom_exception_handler(request: Request, exc: PipelineException):
    request_id = getattr(request.state, "request_id", str(uuid.uuid4())[:8])
    logger.error(f"[{request_id}] PipelineError: {exc.message} [Code: {exc.code}]")
    safe_message = exc.message if settings.ENV == "development" else "Service temporarily unavailable"
    return JSONResponse(status_code=exc.status, content={"error": True, "message": safe_message, "code": exc.code})

async def generic_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", str(uuid.uuid4())[:8])
    logger.exception(f"[{request_id}] Unhandled exception")
    return JSONResponse(status_code=500, content={"error": True, "message": "Internal server error", "code": "INTERNAL_ERROR"})