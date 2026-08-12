#!/usr/bin/env python
"""Entry point: python run_challenge3.py"""

import asyncio
import sys

from exposure_browser_agent.challenge3_job_applications import run

if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
