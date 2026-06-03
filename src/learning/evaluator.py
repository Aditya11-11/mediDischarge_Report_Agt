"""
src.learning.evaluator — Performance evaluation harness for the agent.
Runs multi-round cycles to measure learning improvement from doctor feedback.
"""

from __future__ import annotations

import json
from pathlib import Path
from src.agent.core import DischargeSummaryAgent
from src.learning.simulator import DoctorSimulator
from src.learning.metrics import Metrics
from src.learning.memory import CorrectionMemory

class AgentEvaluator:
    """Orchestrates learning evaluation rounds."""

    def __init__(self, model_id: str, token: str, output_dir: str | Path):
        self.model_id = model_id
        self.token = token
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.memory = CorrectionMemory(self.output_dir / "learning_store.json")
        self.doctor = DoctorSimulator(model_id, token)

    def run_eval(self, pdf_path: Path, rounds: int = 2):
        """Run multiple rounds of generation and correction."""
        results = []
        for i in range(rounds):
            agent = DischargeSummaryAgent(f"eval_r{i}", self.model_id, self.token)
            
            # Inject memory into agent context (simplified)
            summary = agent.run(pdf_path)
            
            # Doctor correction
            from src.tools.pdf import PDFExtractor
            raw_text = PDFExtractor.get_full_text(pdf_path)
            edited_json = self.doctor.review(summary, raw_text)
            
            reward = Metrics.get_reward(json.loads(summary.model_dump_json()), edited_json)
            self.memory.add_entry(json.loads(summary.model_dump_json()), edited_json, reward)
            results.append(reward)
            
        return results
