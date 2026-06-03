"""
src.learning.memory — Persistent memory for clinical agent self-improvement.
Stores past doctor edits to provide few-shot context for future generations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict

class CorrectionMemory:
    """Accumulates draft/edit pairs to improve agent performance over time."""

    def __init__(self, storage_path: str | Path):
        self.storage_path = Path(storage_path)
        self.memory: List[Dict] = []
        self._load()

    def _load(self):
        if self.storage_path.exists():
            with open(self.storage_path) as f:
                self.memory = json.load(f)

    def add_entry(self, draft: dict, edited: dict, reward: float):
        """Append a new learning entry to memory."""
        self.memory.append({
            "draft_diag": draft.get("primary_diagnosis"),
            "edit_diag": edited.get("primary_diagnosis"),
            "reward": reward
        })
        with open(self.storage_path, "w") as f:
            json.dump(self.memory[-20:], f, indent=2)  # Keep last 20

    def get_few_shot_context(self) -> str:
        """Retrieve historical examples as text for prompt injection."""
        if not self.memory: return ""
        lines = ["\n### Past Corrections:"]
        for entry in self.memory[-3:]:  # Show top 3
            lines.append(f"- Draft: {entry['draft_diag']} | Correction: {entry['edit_diag']}")
        return "\n".join(lines)
