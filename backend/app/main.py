import os
import sys
import logging
import psutil
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.exceptions import custom_exception_handler, generic_exception_handler, PipelineException
from .middleware.logging import LoggingMiddleware
from .api.analysis_routes import router as analysis_router
from .config import settings, validate_config_on_startup, get_ai_backend_status
from .agents.sentiment import load_finbert_on_startup
from .services.observability import Colors
from .storage.cache import CacheManager

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger = logging.getLogger(__name__)
    print(f"{Colors.BOLD}OpenClaw{Colors.RESET} {Colors.DIM}·{Colors.RESET} Initializing pipeline...", flush=True)
    
    validate_config_on_startup()
    load_finbert_on_startup()
    
    app.state.cache_manager = CacheManager() if settings.ENABLE_CACHE else None
    if app.state.cache_manager:
        await app.state.cache_manager.init_db()
    
    mem = psutil.virtual_memory()
    print(f"{Colors.DIM}Memory:{Colors.RESET} {mem.available / (1024**3):.1f}GB free {Colors.DIM}·{Colors.RESET} {psutil.cpu_count(logical=True)} cores", flush=True)
    print(f"{Colors.DIM}AI Backend:{Colors.RESET} {get_ai_backend_status()}", flush=True)
    if not settings.USE_OPENAI:
        print(f"{Colors.DIM}Ollama:{Colors.RESET} {settings.OLLAMA_BASE_URL} {Colors.DIM}({settings.OLLAMA_MODEL}){Colors.RESET}", flush=True)
    print(f"{Colors.DIM}NewsAPI:{Colors.RESET} {'configured' if settings.API_KEY_NEWS else 'not set'}", flush=True)
    print(f"{Colors.GREEN}Ready{Colors.RESET} {Colors.DIM}·{Colors.RESET} 0.0.0.0:8000", flush=True)
    
    yield
    
    print(f"{Colors.YELLOW}Shutting down...{Colors.RESET}", flush=True)
    if app.state.cache_manager:
        await app.state.cache_manager.close()
    print(f"{Colors.GREEN}Shutdown complete{Colors.RESET}", flush=True)

app = FastAPI(
    title="Financial AI Multi-Agent System",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None
)

raw_origins = os.getenv("ALLOWED_ORIGINS", "*")
allowed_origins = [o.strip() for o in raw_origins.split(",") if o.strip()] if raw_origins != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.add_exception_handler(PipelineException, custom_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)
app.add_middleware(LoggingMiddleware)
app.include_router(analysis_router, prefix="/api/v1")