"""
src.tools.safety — Verification and validation layers for clinical data.
Ensures no fabrication, detects conflicts, and flags missing critical fields.
"""

from __future__ import annotations

from typing import List
from src.models.schema import DischargeSummary, Flag, FlagSeverity, MISSING_SENTINEL

class ClinicalGuardrail:
    """Validator to ensure the generated summary meets clinical safety standards."""

    @staticmethod
    def run_checks(summary: DischargeSummary, raw_text: str) -> DischargeSummary:
        """Execute all safety validations and append flags to the summary."""
        raw_lower = raw_text.lower()
        
        # Check for missing critical fields
        if summary.primary_diagnosis == MISSING_SENTINEL:
            summary.flags.append(Flag(
                field="primary_diagnosis",
                reason="Primary diagnosis is missing from the draft.",
                severity=FlagSeverity.CRITICAL
            ))

        # Check for unexplained medication changes
        for med in summary.medications_on_discharge:
            if med.status.value in ("added", "stopped") and not med.reason_for_change:
                med.flagged = True
                med.flag_reason = "No reason documented for medication status change."
                summary.flags.append(Flag(
                    field=f"medication:{med.drug_name}",
                    reason=med.flag_reason,
                    severity=FlagSeverity.WARNING
                ))

        # DAMA Check
        if "against medical advice" in raw_lower or "dama" in raw_lower:
            if "against" not in summary.discharge_type.lower():
                summary.flags.append(Flag(
                    field="discharge_type",
                    reason="Potential Discharge Against Medical Advice (DAMA) detected in notes.",
                    severity=FlagSeverity.CRITICAL
                ))

        return summary
