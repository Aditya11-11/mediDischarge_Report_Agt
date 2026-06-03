"""
src.agent.core — Orchestrator for the Discharge Summary Agent.
Manages the ReAct loop, tool invocation, and final synthesis.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from huggingface_hub import InferenceClient

from src.agent.prompts import SYSTEM_PROMPT, PLAN_PROMPT_TEMPLATE, TOOL_RESULT_TEMPLATE, SYNTHESIS_PROMPT_TEMPLATE
from src.agent.tracer import AgentTracer
from src.tools.clinical import TOOL_REGISTRY
from src.tools.pdf import PDFExtractor
from src.tools.safety import ClinicalGuardrail
from src.models.schema import DischargeSummary, MISSING_SENTINEL


class DischargeSummaryAgent:
    """AI Agent that reasons through clinical notes to build a summary draft."""

    def __init__(self, patient_id: str, model_id: str, token: str, max_steps: int = 10):
        self.patient_id = patient_id
        self.model_id = model_id
        self.client = InferenceClient(model=model_id, token=token)
        self.tracer = AgentTracer(patient_id, model_id)
        self.max_steps = max_steps
        self.extracted_data: Dict[str, Any] = {}

    def run(self, pdf_path: str | Path) -> DischargeSummary:
        """Execute the agent loop on a patient PDF document."""
        raw_text = PDFExtractor.get_full_text(pdf_path)
        
        # 1. Planning/Loop
        final_json = self._agent_loop(raw_text)
        
        # 2. Synthesis & Schema Conversion
        summary = self._finalize_summary(final_json, raw_text)
        
        # 3. Validation
        summary = ClinicalGuardrail.run_checks(summary, raw_text)
        return summary

    def _agent_loop(self, raw_text: str) -> str:
        """Run the ReAct cycle until synthesis or max steps."""
        step = 0
        conversation = [{"role": "user", "content": PLAN_PROMPT_TEMPLATE.format(
            num_pages=raw_text.count("Page"),
            preview_text=raw_text[:2000],
            tool_list=", ".join(TOOL_REGISTRY.keys())
        )}]

        while step < self.max_steps:
            step += 1
            self.tracer.start_step(step)
            
            resp = self._call_llm(conversation)
            thought, action, inputs = self._parse_resp(resp)
            self.tracer.log_state(thought, action, inputs)

            if action == "SYNTHESIZE":
                self.tracer.complete_step("Proceeding to synthesis", True, "END")
                break

            # Execute tool
            if action in TOOL_REGISTRY:
                result = TOOL_REGISTRY[action](text=raw_text, **inputs)
                if result["success"]:
                    self.extracted_data.update(result["data"])
                self.tracer.complete_step(result, result["success"], "CONTINUE")
                
                conversation.append({"role": "assistant", "content": resp})
                conversation.append({"role": "user", "content": TOOL_RESULT_TEMPLATE.format(
                    tool_name=action, status="OK", result=json.dumps(result, indent=2),
                    steps_used=step, max_steps=self.max_steps
                )})
            else:
                self.tracer.complete_step("Tool not found", False, "RETRY")

        return self._synthesize_final(raw_text)

    def _call_llm(self, messages: List[Dict]) -> str:
        combined = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
        return self.client.chat_completion(messages=combined, max_tokens=1000).choices[0].message.content

    def _parse_resp(self, text: str) -> tuple[str, str, Dict]:
        thought = re.search(r"<THOUGHT>(.*?)</THOUGHT>", text, re.S)
        action = re.search(r"<ACTION>(.*?)</ACTION>", text, re.S)
        inputs = re.search(r"<INPUTS>(.*?)</INPUTS>", text, re.S)
        
        return (
            thought.group(1).strip() if thought else "",
            action.group(1).strip() if action else "SYNTHESIZE",
            json.loads(inputs.group(1).strip()) if inputs else {}
        )

    def _synthesize_final(self, raw_text: str) -> str:
        msg = SYNTHESIS_PROMPT_TEMPLATE.format(
            extracted_data=json.dumps(self.extracted_data, indent=2)
        )
        return self._call_llm([{"role": "user", "content": msg}])

    def _finalize_summary(self, json_data: str, raw_text: str) -> DischargeSummary:
        try:
            # Simple cleanup for JSON extraction from LLM markdown
            clean_json = re.search(r"\{.*\}", json_data, re.S).group(0)
            data = json.loads(clean_json)
            return DischargeSummary(**data)
        except:
            return DischargeSummary(primary_diagnosis="Error during synthesis")
