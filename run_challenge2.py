#!/usr/bin/env python
"""Entry point: python run_challenge2.py"""

import asyncio
import sys

from exposure_browser_agent.challenge2_project_submission import run

if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
