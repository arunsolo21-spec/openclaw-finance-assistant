import warnings
warnings.filterwarnings("ignore")

import sys
import os
import signal
import logging
import platform
import psutil
import uvicorn
from app.config import settings
from app.services.observability import Colors

os.environ["CLI_DISPLAY"] = "true"

def print_banner():
    print(f"{Colors.BOLD}OpenClaw{Colors.RESET} {Colors.DIM}Financial AI Pipeline{Colors.RESET}", flush=True)
    print(f"{Colors.DIM}Platform:{Colors.RESET} {platform.system()} {platform.release()} {Colors.DIM}·{Colors.RESET} Python {platform.python_version()}", flush=True)
    mem = psutil.virtual_memory()
    print(f"{Colors.DIM}Memory:{Colors.RESET} {mem.available / (1024**3):.1f}GB free {Colors.DIM}·{Colors.RESET} {psutil.cpu_count(logical=True)} cores", flush=True)
    print(f"{Colors.DIM}Environment:{Colors.RESET} {settings.ENV.upper()} {Colors.DIM}·{Colors.RESET} AI: {'Ollama' if not settings.USE_OPENAI else 'OpenAI'}", flush=True)
    print()

def handle_exit(signum, frame):
    print(f"\n{Colors.YELLOW}Shutting down...{Colors.RESET}", flush=True)
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)

    print_banner()
    print(f"{Colors.CYAN}Starting server on 0.0.0.0:8000{Colors.RESET}", flush=True)

    config = uvicorn.Config(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        log_level="warning",
        access_log=False,
        timeout_keep_alive=5,
        limit_concurrency=100,
        backlog=2048,
        reload=False
    )

    server = uvicorn.Server(config)
    try:
        server.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Interrupted by user. Exiting...{Colors.RESET}", flush=True)
    except Exception as e:
        print(f"{Colors.RED}Fatal error: {e}{Colors.RESET}", flush=True)
        sys.exit(1)
    finally:
        print(f"{Colors.GREEN}Server stopped.{Colors.RESET}", flush=True)