"""
src.tools.clinical — Specialized clinical extraction tools for the agent.
Provides regex-based and pattern-matching extractors for medical data.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Callable
from src.models.schema import MISSING_SENTINEL, PENDING_SENTINEL

class ClinicalTools:
    """Registry of extraction methods used by the AI agent."""

    @staticmethod
    def extract_demographics(text: str, **_) -> Dict:
        """Parse patient demographics (Name, Age, Gender, ID)."""
        res = {"patient_name": MISSING_SENTINEL, "patient_age": MISSING_SENTINEL, 
               "patient_gender": MISSING_SENTINEL, "patient_id": MISSING_SENTINEL}
        
        name_m = re.search(r"Name\s*[:\-]\s*([A-Za-z ]+)", text, re.I)
        if name_m: res["patient_name"] = name_m.group(1).strip()
        
        age_m = re.search(r"Age\s*[:\-]\s*(\d+)", text, re.I)
        if age_m: res["patient_age"] = age_m.group(1).strip() + " yrs"
        
        id_m = re.search(r"(?:MRN|IP NO)\s*[:\-]\s*([A-Za-z0-9]+)", text, re.I)
        if id_m: res["patient_id"] = id_m.group(1).strip()
        
        return {"success": True, "data": res}

    @staticmethod
    def extract_diagnoses(text: str, **_) -> Dict:
        """Extract primary and secondary diagnoses."""
        res = {"primary_diagnosis": MISSING_SENTINEL, "secondary_diagnoses": []}
        
        diag_m = re.search(r"(?:Diagnosis|Final Diagnosis)\s*[:\-]\s*([^\n\.]+)", text, re.I)
        if diag_m: res["primary_diagnosis"] = diag_m.group(1).strip()
        
        return {"success": True, "data": res}
    
    @staticmethod
    def extract_meds(text: str, **_) -> Dict:
        """Extract discharge medications."""
        meds = []
        pattern = r"(?:Tab|Cap|Inj|Syp)\.?\s+([A-Za-z ]+)\s+(\d+\s*mg)?\s+([0-9\-]+)?"
        for m in re.finditer(pattern, text, re.I):
            meds.append({
                "drug_name": m.group(1).strip(),
                "dose_discharge": m.group(2),
                "frequency": m.group(3),
                "status": "added"
            })
        return {"success": True, "data": {"medications_on_discharge": meds}}

TOOL_REGISTRY: Dict[str, Callable] = {
    "extract_demographics": ClinicalTools.extract_demographics,
    "extract_diagnoses": ClinicalTools.extract_diagnoses,
    "extract_meds": ClinicalTools.extract_meds,
}
