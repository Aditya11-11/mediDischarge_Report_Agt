"""
config.py — Centralised configuration for the Discharge Summary Agent.
Loads all settings from environment variables or .env file.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
load_dotenv()


# ─────────────────────────────────────────────────
# LLM / Inference settings
# ─────────────────────────────────────────────────
LLM_MODEL_ID: str = os.getenv("LLM_MODEL_ID", "Qwen/Qwen2.5-7B-Instruct")
HF_TOKEN: str = os.getenv("HF_TOKEN", "")

# ─────────────────────────────────────────────────
# Agent control
# ─────────────────────────────────────────────────
MAX_STEPS: int = int(os.getenv("MAX_STEPS", "15"))
MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY: float = float(os.getenv("RETRY_DELAY", "1.5"))  # seconds

# ─────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────
PATIENT_DATA_DIR: Path = Path(os.getenv("PATIENT_DATA_DIR", "."))
OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "./output"))

# ─────────────────────────────────────────────────
# Safety guardrail settings
# ─────────────────────────────────────────────────
# Minimum character length for a field to be considered "populated" (not missing)
MIN_FIELD_LENGTH: int = 3

# Special sentinel values used in output
MISSING_SENTINEL: str = "[MISSING]"
PENDING_SENTINEL: str = "[PENDING]"
CONFLICT_PREFIX: str = "[CONFLICT:"

# ─────────────────────────────────────────────────
# Part 2 — Learning settings
# ─────────────────────────────────────────────────
FEW_SHOT_K: int = int(os.getenv("FEW_SHOT_K", "3"))
BEST_OF_N: int = int(os.getenv("BEST_OF_N", "3"))


def validate_config() -> None:
    """Raise an error if critical config is missing."""
    if not HF_TOKEN:
        raise EnvironmentError(
            "HF_TOKEN environment variable is not set. "
            "Please set it in your .env file or shell environment.\n"
            "Get your token at: https://huggingface.co/settings/tokens"
        )


def ensure_output_dir() -> Path:
    """Create the output directory if it doesn't already exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR
