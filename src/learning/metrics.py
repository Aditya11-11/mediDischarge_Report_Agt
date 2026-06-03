"""
src.learning.metrics — Evaluation metrics for clinical summary quality.
Calculates similarity and reward signals for doctor-in-the-loop cycles.
"""

from __future__ import annotations

import difflib

class Metrics:
    """Utilities for comparing draft vs edited clinical summaries."""

    @staticmethod
    def compute_similarity(text_a: str, text_b: str) -> float:
        """Calculate the normalized similarity ratio between two strings."""
        if not text_a or not text_b: return 0.0
        return difflib.SequenceMatcher(None, text_a, text_b).ratio()

    @staticmethod
    def get_reward(draft: dict, edited: dict) -> float:
        """Compute an overall reward score (0-1) based on edit distance."""
        # Focus on critical fields: diagnosis and hospital course
        diag_sim = Metrics.compute_similarity(
            str(draft.get("primary_diagnosis", "")), 
            str(edited.get("primary_diagnosis", ""))
        )
        course_sim = Metrics.compute_similarity(
            str(draft.get("hospital_course", "")), 
            str(edited.get("hospital_course", ""))
        )
        return (diag_sim + course_sim) / 2
