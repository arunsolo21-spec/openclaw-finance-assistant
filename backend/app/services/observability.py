import sys
import time
from typing import Any
from ..core.progress_tracker import ProgressTracker

class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    GRAY = "\033[90m"
    MAGENTA = "\033[95m"

class ObservabilityService:
    def __init__(self, tracker: ProgressTracker, debug: bool = False):
        self.tracker = tracker
        self.step_timings: dict[int, float] = {}
        self.debug = debug

    def _print(self, msg: str, color: str = Colors.RESET):
        print(f"{color}{msg}{Colors.RESET}", file=sys.stdout, flush=True)

    async def log_step_start(self, step_id: int, step_name: str):
        self._print(f"  {Colors.DIM}[{step_id}/5]{Colors.RESET} {step_name}...", Colors.CYAN)
        await self.tracker.start_step(step_id)
        self.step_timings[step_id] = time.time()

    async def log_step_success(self, step_id: int, step_name: str, details: str):
        dur = (time.time() - self.step_timings.get(step_id, time.time())) * 1000
        self._print(f"  {Colors.GREEN}✓{Colors.RESET} {Colors.DIM}{step_name}{Colors.RESET} {Colors.DIM}({dur:.0f}ms){Colors.RESET} {details}", Colors.GREEN)
        await self.tracker.complete_step(step_id, details=details, duration_ms=dur)

    async def log_step_failure(self, step_id: int, step_name: str, error_msg: str):
        self._print(f"  {Colors.RED}✗{Colors.RESET} {step_name} failed: {error_msg}", Colors.RED)
        await self.tracker.fail_step(step_id, details=error_msg)

    async def log_step_skip(self, step_id: int, step_name: str, reason: str):
        self._print(f"  {Colors.YELLOW}○{Colors.RESET} {Colors.DIM}{step_name}{Colors.RESET} {Colors.DIM}skipped ({reason}){Colors.RESET}", Colors.YELLOW)
        await self.tracker.skip_step(step_id, reason=reason)

    def update_metric(self, key: str, value: Any):
        if hasattr(self.tracker.metrics, key):
            setattr(self.tracker.metrics, key, value)