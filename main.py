"""
main.py — CLI for Discharge Summary Agent.
Supports Part 1 (Summary Generation) and Part 2 (Learning Evaluation).
"""

from __future__ import annotations

import os
import click
from pathlib import Path
from dotenv import load_dotenv

from src.agent.core import DischargeSummaryAgent
from src.learning.evaluator import AgentEvaluator

load_dotenv()

@click.command()
@click.option("--pdf", help="Path to patient PDF file.")
@click.option("--eval", is_flag=True, help="Run learning evaluation rounds.")
@click.option("--out", default="./output", help="Output directory.")
def main(pdf: str, eval: bool, out: str):
    """Clinical Agent CLI orchestrator."""
    if not pdf:
        print("Error: --pdf path required.")
        return

    token = os.getenv("HF_TOKEN")
    model = os.getenv("LLM_MODEL_ID", "Qwen/Qwen2.5-7B-Instruct")
    
    if not eval:
        print(f"[*] Extracting summary for {Path(pdf).name}...")
        agent = DischargeSummaryAgent("cli_run", model, token)
        summary = agent.run(pdf)
        
        out_path = Path(out) / "summary.txt"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w") as f:
            f.write(summary.to_readable_text())
        print(f"[*] Done. Summary saved to {out_path}")
    else:
        print(f"[*] Running learning evaluation for {Path(pdf).name}...")
        ev = AgentEvaluator(model, token, out)
        scores = ev.run_eval(Path(pdf), rounds=2)
        print(f"[*] Resulting reward scores: {scores}")

if __name__ == "__main__":
    main()
