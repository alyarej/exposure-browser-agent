#!/usr/bin/env python
"""List every model your Bedrock API key can see through the Mantle endpoint.

Run this once after filling in .env to find the exact model id for Gemma 4
31B (or whichever model you were assigned), then copy it into
BEDROCK_MODEL_ID in .env.

Usage: uv run python scripts/list_models.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from openai import OpenAI

from exposure_browser_agent import config


def main() -> None:
    client = OpenAI(base_url=config.BEDROCK_MANTLE_BASE_URL, api_key=config.BEDROCK_MANTLE_API_KEY)
    models = client.models.list()
    print(f"{config.BEDROCK_MANTLE_BASE_URL} adresinden erişilebilen modeller:\n")
    for model in models.data:
        print(f"  {model.id}")


if __name__ == "__main__":
    main()
