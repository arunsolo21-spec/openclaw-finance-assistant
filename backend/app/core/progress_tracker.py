import time
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from ..models.response_schemas import PipelineStep, ExecutionMetrics

class ProgressTracker:
    def __init__(self, ticker: str):
        self.ticker = ticker
        self.steps: List[PipelineStep] = []
        self.metrics = ExecutionMetrics()
        self.status = "running"
        self.active_step_id: Optional[int] = None
        self.start_time = time.time()
        self._lock = asyncio.Lock()
        self.step_start_times: Dict[int, float] = {}

    async def add_step(self, step_id: int, name: str) -> None:
        async with self._lock:
            self.steps.append(PipelineStep(
                step_id=step_id,
                name=name,
                status="pending",
                started_at=None,
                completed_at=None,
                duration_ms=None,
                details=""
            ))

    async def start_step(self, step_id: int) -> None:
        async with self._lock:
            for step in self.steps:
                if step.step_id == step_id:
                    step.status = "running"
                    step.started_at = datetime.now(timezone.utc).isoformat()
                    self.active_step_id = step_id
                    self.step_start_times[step_id] = time.time()
                    break

    async def complete_step(self, step_id: int, details: str = "", duration_ms: Optional[float] = None) -> None:
        start = self.step_start_times.get(step_id, time.time())
        dur = duration_ms if duration_ms is not None else (time.time() - start) * 1000
        async with self._lock:
            for step in self.steps:
                if step.step_id == step_id:
                    step.status = "completed"
                    step.completed_at = datetime.now(timezone.utc).isoformat()
                    step.duration_ms = round(dur, 2)
                    step.details = details
                    self.active_step_id = None
                    break

    async def fail_step(self, step_id: int, details: str = "") -> None:
        async with self._lock:
            for step in self.steps:
                if step.step_id == step_id:
                    step.status = "failed"
                    step.completed_at = datetime.now(timezone.utc).isoformat()
                    step.details = details
                    self.active_step_id = None
                    break

    async def skip_step(self, step_id: int, reason: str = "Condition not met") -> None:
        async with self._lock:
            for step in self.steps:
                if step.step_id == step_id:
                    step.status = "skipped"
                    step.details = reason
                    step.completed_at = datetime.now(timezone.utc).isoformat()
                    break

    def get_metrics(self) -> Dict[str, Any]:
        return {
            "total_duration_ms": round((time.time() - self.start_time) * 1000, 2),
            **self.metrics.model_dump()
        }