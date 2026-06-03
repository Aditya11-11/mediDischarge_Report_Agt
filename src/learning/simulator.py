"""
src.learning.simulator — Simulation of senior physician feedback.
Automates the 'Doctor-in-the-Loop' review process for evaluation purposes.
"""

from __future__ import annotations

import json
import re
from typing import Dict
from huggingface_hub import InferenceClient
from src.models.schema import DischargeSummary

class DoctorSimulator:
    """LLM agent that emulates an attending physician reviewing drafts."""

    def __init__(self, model_id: str, token: str):
        self.client = InferenceClient(model=model_id, token=token)

    def review(self, summary: DischargeSummary, raw_text: str) -> dict:
        """Apply clinical review policy and return corrected summary JSON."""
        prompt = f"""Review this discharge summary draft against the raw notes.
Draft: {summary.model_dump_json()}
Notes: {raw_text[:2000]}

Correct only if facts are wrong or missing. Return ONLY a JSON object."""
        
        resp = self.client.chat_completion(
            messages=[{"role": "user", "content": prompt}], 
            max_tokens=1000
        ).choices[0].message.content
        
        try:
            return json.loads(re.search(r"\{.*\}", resp, re.S).group(0))
        except:
            return json.loads(summary.model_dump_json())
