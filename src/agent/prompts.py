"""
src.agent.prompts — LLM prompt templates with structured ReAct instructions.
Defines system behavior and multi-step reasoning guidelines.
"""

from __future__ import annotations

# Sentinel references shared across modules
MISSING = "[MISSING]"
PENDING = "[PENDING]"
CONFLICT = "[CONFLICT:"

SYSTEM_PROMPT = f"""You are a clinical AI agent designed to extract information and generate discharge summaries.
Adhere strictly to these principles:
1. Grounding: Every claim must be supported by the provided source text.
2. Factuality: Never fabricate facts. Use `{MISSING}` or `{PENDING}` if data is unavailable.
3. Safety: Flag clinical contradictions or unexplained medication changes with `{CONFLICT}`.

### Reasoning Format:
For every step, provide:
<THOUGHT>Explain your goal and why you are choosing the next tool.</THOUGHT>
<ACTION>tool_name</ACTION>
<INPUTS>{{"param": "value"}}</INPUTS>

When complete, use ACTION: SYNTHESIZE.
"""

PLAN_PROMPT_TEMPLATE = """Analyze these patient documents ({num_pages} pages) and identify key clinical information.
Available tools: {tool_list}

Preview:
{preview_text}

Provide your first action."""

TOOL_RESULT_TEMPLATE = """Tool: {tool_name} | Status: {status}
Result:
{result}

Steps: {steps_used}/{max_steps}
Next action?"""

SYNTHESIS_PROMPT_TEMPLATE = """Synthesize the final discharge summary JSON based on all extracted data:
{extracted_data}

Ensure all required fields are populated or marked missing. Flag inconsistencies."""
