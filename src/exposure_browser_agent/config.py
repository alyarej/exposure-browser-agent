"""Environment configuration for the Exposure Browser Agent project."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

load_dotenv(PROJECT_ROOT / ".env")


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable {name!r}. "
            f"Copy .env.example to .env and fill it in."
        )
    return value


AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
BEDROCK_MANTLE_API_KEY = _require("BEDROCK_MANTLE_API_KEY")
BEDROCK_MODEL_ID = os.environ.get("BEDROCK_MODEL_ID", "google.gemma-4-31b-it")
BEDROCK_MANTLE_BASE_URL = os.environ.get(
    "BEDROCK_MANTLE_BASE_URL",
    f"https://bedrock-mantle.{AWS_REGION}.api.aws/v1",
)

PORTAL_BASE_URL = os.environ.get("PORTAL_BASE_URL", "https://student.exposureai.org")

# Agent Lab lives under the Beginner Track and runs entirely against sandbox pages,
# so nothing the agent does here touches the student's real profile, submissions or score.
AGENT_LAB_BASE_URL = f"{PORTAL_BASE_URL}/beginner-track/agent-lab"

# The agent must never leave the portal (Genel Kurallar in the brief).
ALLOWED_DOMAINS = ["student.exposureai.org", "*.exposureai.org"]

# Turn off if BEDROCK_MODEL_ID points at a text-only model (screenshots are
# dropped from the prompt instead of sent as unusable image content).
USE_VISION = os.environ.get("AGENT_USE_VISION", "true").strip().lower() != "false"
