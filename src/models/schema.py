"""
src.models.schema — Data models for the structured discharge summary.
Provides Pydantic schemas for demographics, medications, labs, and the full summary.
"""

from __future__ import annotations

import json
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

# Using string constants for sentinels to avoid absolute import cycles
MISSING_SENTINEL = "[MISSING]"
PENDING_SENTINEL = "[PENDING]"


class MedStatus(str, Enum):
    """Status of a medication relative to admission."""
    ADDED = "added"
    STOPPED = "stopped"
    CHANGED = "changed"
    UNCHANGED = "unchanged"
    UNKNOWN = "unknown"


class FlagSeverity(str, Enum):
    """Urgency level of a clinical flag."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class MedChange(BaseModel):
    """Detailed record of a medication change."""
    drug_name: str
    status: MedStatus = MedStatus.UNKNOWN
    dose_admission: Optional[str] = None
    dose_discharge: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None
    reason_for_change: Optional[str] = None
    flagged: bool = False
    flag_reason: Optional[str] = None


class Flag(BaseModel):
    """Clinical alert or identified conflict within notes."""
    field: str
    reason: str
    severity: FlagSeverity = FlagSeverity.WARNING


class LabResult(BaseModel):
    """Representation of a laboratory test value."""
    test_name: str
    value: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    is_abnormal: bool = False
    is_pending: bool = False


class DischargeSummary(BaseModel):
    """Standardized Clinical Discharge Summary structure."""
    
    # Demographics
    patient_name: str = Field(default=MISSING_SENTINEL)
    patient_age: str = Field(default=MISSING_SENTINEL)
    patient_gender: str = Field(default=MISSING_SENTINEL)
    patient_id: str = Field(default=MISSING_SENTINEL)
    ward_bed: str = Field(default=MISSING_SENTINEL)

    # Admission/Discharge
    admission_date: str = Field(default=MISSING_SENTINEL)
    discharge_date: str = Field(default=MISSING_SENTINEL)
    length_of_stay: str = Field(default=MISSING_SENTINEL)

    # Diagnoses
    primary_diagnosis: str = Field(default=MISSING_SENTINEL)
    secondary_diagnoses: List[str] = Field(default_factory=list)

    # Clinical Narrative
    presenting_complaints: str = Field(default=MISSING_SENTINEL)
    history_of_presenting_illness: str = Field(default=MISSING_SENTINEL)
    past_medical_history: str = Field(default=MISSING_SENTINEL)
    hospital_course: str = Field(default=MISSING_SENTINEL)

    # Procedures & Labs
    procedures: List[str] = Field(default_factory=list)
    key_lab_results: List[LabResult] = Field(default_factory=list)
    vitals_on_admission: str = Field(default=MISSING_SENTINEL)
    vitals_on_discharge: str = Field(default=MISSING_SENTINEL)

    # Medications
    medications_on_admission: List[MedChange] = Field(default_factory=list)
    medications_on_discharge: List[MedChange] = Field(default_factory=list)
    medication_changes_summary: str = Field(default=MISSING_SENTINEL)

    # Discharge Plan
    allergies: List[str] = Field(default_factory=list)
    allergy_status: str = Field(default=MISSING_SENTINEL)
    follow_up_instructions: str = Field(default=MISSING_SENTINEL)
    follow_up_date: str = Field(default=MISSING_SENTINEL)
    follow_up_physician: str = Field(default=MISSING_SENTINEL)
    pending_results: List[str] = Field(default_factory=list)
    discharge_condition: str = Field(default=MISSING_SENTINEL)
    discharge_type: str = Field(default=MISSING_SENTINEL)

    # Flags & Metadata
    flags: List[Flag] = Field(default_factory=list)
    source_documents: List[str] = Field(default_factory=list)
    generated_at: str = Field(default=MISSING_SENTINEL)
    agent_version: str = "1.1.0"

    def to_readable_text(self) -> str:
        """Produce a formatted plain-text representation of the summary."""
        lines = ["# DISCHARGE SUMMARY\n", f"## Patient: {self.patient_name}", f"ID: {self.patient_id} | Age: {self.patient_age} | Gender: {self.patient_gender}\n"]
        lines.append(f"Admission: {self.admission_date} | Discharge: {self.discharge_date}\n")
        lines.append(f"### Primary Diagnosis\n{self.primary_diagnosis}\n")
        lines.append("### Hospital Course")
        lines.append(self.hospital_course + "\n")
        lines.append("### Discharge Medications")
        for m in self.medications_on_discharge:
            lines.append(f"- {m.drug_name} {m.dose_discharge or ''} {m.frequency or ''}")
        return "\n".join(lines)
