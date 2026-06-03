"""
src.agent.tracer — Execution tracing and observability for the clinical agent.
Records step-by-step reasoning, actions, and results for transparency.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from rich.console import Console

console = Console()


@dataclass
class TraceStep:
    """Represents a single atomic step in the agent's reasoning cycle."""
    step_number: int
    timestamp: str
    reasoning: Optional[str] = None
    action: Optional[str] = None
    action_inputs: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    result_success: bool = True
    decision: Optional[str] = None
    duration_ms: Optional[float] = None


class AgentTracer:
    """Main tracer class for capturing and persisting agent execution logs."""

    def __init__(self, patient_id: str, model_id: str) -> None:
        self.patient_id = patient_id
        self.model_id = model_id
        self.started_at = datetime.now().isoformat()
        self.steps: List[TraceStep] = []
        self._current_step: Optional[TraceStep] = None
        self._step_start = 0.0

    def start_step(self, step_num: int) -> None:
        """Initialize a new trace step."""
        self._step_start = time.time()
        self._current_step = TraceStep(
            step_number=step_num,
            timestamp=datetime.now().isoformat()
        )

    def log_state(self, reasoning: str, action: str, inputs: Dict) -> None:
        """Record the agent's plan and intended action."""
        if self._current_step:
            self._current_step.reasoning = reasoning
            self._current_step.action = action
            self._current_step.action_inputs = inputs

    def complete_step(self, result: Any, success: bool, decision: str) -> None:
        """Finalize the current step with outcome and next decision."""
        if self._current_step:
            self._current_step.result = result
            self._current_step.result_success = success
            self._current_step.decision = decision
            self._current_step.duration_ms = (time.time() - self._step_start) * 1000
            self.steps.append(self._current_step)
            self._current_step = None

    def save(self, output_dir: Path) -> Path:
        """Serialize the trace to a JSON file."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"trace_{self.patient_id}.json"
        data = {
            "patient_id": self.patient_id,
            "model": self.model_id,
            "started_at": self.started_at,
            "steps": [asdict(s) for s in self.steps]
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return path
