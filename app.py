"""
app.py — Gradio Web Interface for Discharge Summary Agent.
Features PDF upload, real-time agent trace, and structured output display.
Designed for deployment on Hugging Face Spaces.
"""

from __future__ import annotations

import os
import gradio as gr
from pathlib import Path
from dotenv import load_dotenv

from src.agent.core import DischargeSummaryAgent
from src.models.schema import DischargeSummary

load_dotenv()

def process_transcript(pdf_file, hf_token):
    """Gradio handler for summary generation."""
    if not pdf_file:
        return "Please upload a clinical record PDF.", "", []
    
    token = hf_token or os.getenv("HF_TOKEN")
    if not token:
        return "Error: Hugging Face API Token required.", "", []

    try:
        agent = DischargeSummaryAgent(
            patient_id="web_upload",
            model_id=os.getenv("LLM_MODEL_ID", "Qwen/Qwen2.5-7B-Instruct"),
            token=token
        )
        
        summary = agent.run(pdf_file.name)
        
        # Format trace for UI
        trace_steps = []
        for step in agent.tracer.steps:
            trace_steps.append([
                f"Step {step.step_number}",
                step.reasoning,
                f"{step.action}({step.action_inputs})",
                "Success" if step.result_success else "Failure"
            ])

        return (
            summary.to_readable_text(),
            summary.model_dump_json(indent=2),
            trace_steps
        )
    except Exception as e:
        return f"Processing Error: {str(e)}", "", []

# --- Gradio UI Design ---
with gr.Blocks(title="🏥 AI Discharge Summary Agent", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🏥 Clinical Discharge Summary Agent")
    gr.Markdown("Transform messy hospital notes into structured, clinically-safe discharge summaries.")
    
    with gr.Row():
        with gr.Column(scale=1):
            pdf_input = gr.File(label="Upload Patient Record (PDF)", file_types=[".pdf"])
            token_input = gr.Textbox(label="Hugging Face Token (optional if set in env)", type="password")
            run_btn = gr.Button("Generate Summary", variant="primary")
        
        with gr.Column(scale=2):
            with gr.Tabs():
                with gr.Tab("📝 Plain Text Summary"):
                    text_output = gr.TextArea(label="Draft Summary", interactive=False, lines=20)
                with gr.Tab("📊 Structured JSON"):
                    json_output = gr.JSON(label="Full Data")
                with gr.Tab("🔍 Agent Trace"):
                    trace_output = gr.HighlightedText(
                        label="Reasoning Path",
                        combine_adjacent=True,
                        show_legend=True,
                    )
                    trace_table = gr.Dataframe(
                        headers=["Step", "Reasoning", "Action", "Status"],
                        label="Detailed Execution Log"
                    )

    run_btn.click(
        fn=process_transcript,
        inputs=[pdf_input, token_input],
        outputs=[text_output, json_output, trace_table]
    )

if __name__ == "__main__":
    demo.launch()
