"""Challenge 2 — Project Submission Agent.

Goal      : Read the brief and the five sandbox project options ON THE PAGE,
            reason about which project the brief describes, and submit it.
Input     : data/submission.md (GitHub URL + Demo URL ONLY — the correct
            project name is deliberately absent so nothing here or in the
            code hard-codes the answer).
Login     : Manual — student completes the Magic Link login, agent reuses the
            same authenticated browser session (see browser.py).
Navigation: Beginner Track -> Agent Lab -> Project Submission Agent
            ({CHALLENGE_URL}).
Tools     : navigate, click, input, select_dropdown, dropdown_options,
            find_text, extract, scroll, wait, done — nothing else.
Yasaklar  : Never hard-code or guess the project name outside of what the
            on-page brief justifies; never click "Testi sıfırla"; never leave
            student.exposureai.org; never submit URLs that don't come from
            submission.md.
Success   : The "Doğru proje ✓" confirmation is visible after submitting —
            verified with find_text/extract, not assumed.
Recovery  : If the wrong project was flagged, re-read the brief and the
            project descriptions, pick a different option, and resubmit once.
"""

from __future__ import annotations

import asyncio

from browser_use import Agent

from . import config
from .browser import build_browser, build_tools, start_and_wait_for_login
from .llm import get_llm
from .profile_data import load_submission_md

CHALLENGE_URL = f"{config.AGENT_LAB_BASE_URL}/project-submission"

TASK_TEMPLATE = """\
You are completing a SANDBOX project-submission form on the Exposure AI \
Academy student portal (Agent Lab). This sandbox never touches the \
student's real submissions or score.

GOAL
Open the Project Submission Agent challenge page. It shows a written brief \
describing one specific student project, plus a dropdown listing five \
candidate project names with short descriptions. Read the brief and every \
candidate description carefully, reason about which single project actually \
matches the brief, select it, fill in the repo/demo links below, and submit.

SUBMISSION DATA (from submission.md — use these links exactly, verbatim):
---
{submission_md}
---

Note: submission.md deliberately does NOT tell you which project is correct.
You must determine that yourself by reading the brief and the candidate
descriptions on the page. Do not guess without reading — the brief text
contains enough detail to eliminate every option except one.

NAVIGATION
Go to {url}. Read the "Brif" section fully, then read every option in the \
"PROJE" dropdown (open it and read all five descriptions with \
dropdown_options before choosing).

FIELD MAPPING
- PROJE -> the one project whose description matches the brief (a real \
<select>, use select_dropdown)
- REPO BAĞLANTISI -> the GitHub URL from the submission data above
- DEMO BAĞLANTISI -> the Demo URL from the submission data above

TOOLS AVAILABLE
navigate, click, input, select_dropdown, dropdown_options, find_text, \
extract, scroll, wait, done. Nothing else is available to you.

YASAKLAR (forbidden)
- Never pick a project without first reading the brief and all five \
candidate descriptions — no shortcuts, no memorized answer.
- Never type a repo or demo URL that isn't exactly the one given above.
- Never click "Testi sıfırla".
- Never navigate outside student.exposureai.org.

SUCCESS CRITERION
The task is complete ONLY when the page shows the "Doğru proje ✓" \
confirmation after you click "Gönder". Use find_text or extract to actually \
confirm that text is present — do not call done just because the click \
itself succeeded.

RECOVERY
- If the confirmation instead indicates the wrong project was selected, \
re-read the brief and the remaining candidate descriptions, pick a \
different one, and resubmit once.
- If the repo/demo fields reject the submitted values, re-check they exactly \
match the submission data above (protocol, trailing slashes) and retry once.
- If you cannot confidently match any option to the brief after reading \
carefully, STOP and call done with success=false explaining why, instead of \
guessing.
"""


def build_task() -> str:
    return TASK_TEMPLATE.format(submission_md=load_submission_md(), url=CHALLENGE_URL)


async def run() -> bool:
    browser = build_browser()
    await start_and_wait_for_login(browser)
    try:
        agent = Agent(
            task=build_task(),
            llm=get_llm(),
            browser_session=browser,
            tools=build_tools(),
            use_vision=config.USE_VISION,
            extend_system_message=(
                "Stay strictly on student.exposureai.org. Choose the project "
                "only from reasoning over the on-page brief — never from a "
                "memorized or hard-coded name. Never click a reset / "
                "'sıfırla' control."
            ),
        )
        history = await agent.run()
        success = bool(history.is_successful())
        print("\nChallenge 2 sonucu:", "BAŞARILI ✓" if success else "BAŞARISIZ")
        return success
    finally:
        await browser.stop()


if __name__ == "__main__":
    asyncio.run(run())
