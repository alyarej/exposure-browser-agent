"""Loads the student-authored *.md data files that feed each challenge.

Reading these in plain Python (not via an agent file tool) means the agent
never needs filesystem access — the data is simply part of its task text.
"""

from __future__ import annotations

from pathlib import Path

from . import config


def _load(filename: str) -> str:
    path = config.DATA_DIR / filename
    if not path.exists():
        example = config.DATA_DIR / filename.replace(".md", ".example.md")
        hint = f" (see {example.name} for the expected format)" if example.exists() else ""
        raise FileNotFoundError(f"Missing {path}{hint}. Create it before running this challenge.")
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"{path} is empty.")
    return content


def load_profile_md() -> str:
    return _load("profile.md")


def load_submission_md() -> str:
    return _load("submission.md")


def load_job_profile_md() -> str:
    return _load("job_profile.md")
