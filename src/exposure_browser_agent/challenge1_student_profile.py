"""Challenge 1 — Student Profile Agent.

Goal      : Fill the sandbox "Sandbox öğrenci profili" form from data/profile.md
            and save it.
Input     : data/profile.md (Ad Soyad, Okul, Sınıf, İlgi Alanı, Ajanın Hedefi).
Login     : Manual — student completes the Magic Link login, agent reuses the
            same authenticated browser session (see browser.py).
Navigation: Beginner Track -> Agent Lab -> Student Profile Agent
            ({CHALLENGE_URL}).
Tools     : navigate, click, input, select_dropdown, dropdown_options,
            find_text, extract, scroll, wait, done — nothing else is granted
            (see browser.EXCLUDED_ACTIONS).
Yasaklar  : Never invent data not in profile.md; never click "Testi sıfırla";
            never leave student.exposureai.org; never submit an incomplete
            form.
Success   : The "Kaydedildi ✓" badge is visible after saving — verified with
            find_text/extract, not assumed from a successful click.
Recovery  : On a validation error, read the message and fix only the field(s)
            it names, then retry once. If required data is missing from
            profile.md, stop and report which field is missing instead of
            guessing.
"""

from __future__ import annotations

import asyncio

from browser_use import Agent

from . import config
from .browser import build_browser, build_tools, start_and_wait_for_login
from .llm import get_llm
from .profile_data import load_profile_md

CHALLENGE_URL = f"{config.AGENT_LAB_BASE_URL}/student-profile"

TASK_TEMPLATE = """\
You are filling in a SANDBOX student-profile form on the Exposure AI Academy \
student portal (Agent Lab). This sandbox never touches the student's real \
profile or score, so mistakes here are safe — but you must still be accurate.

GOAL
Open the Student Profile Agent challenge page, fill in all five fields from \
the student data below, click "Kaydet", and confirm the save actually \
succeeded before finishing.

STUDENT DATA (from profile.md — this is the ONLY source of truth, do not use \
any other information):
---
{profile_md}
---

NAVIGATION
Go to {url} — the "Sandbox öğrenci profili" panel on the right has five \
fields: Ad Soyad, Okul, Sınıf (a dropdown), İlgi Alanı, Ajanın Hedefi.

FIELD MAPPING
- Ad Soyad -> the student's full name
- Okul -> the student's school
- Sınıf -> first read the dropdown's actual options, then pick whichever \
option best matches the student's stated grade. It is a real <select> \
element — use the select_dropdown tool, don't try to type into it.
- İlgi Alanı -> the student's interest area
- Ajanın Hedefi -> the student's stated goal for this agent

TOOLS AVAILABLE
navigate, click, input, select_dropdown, dropdown_options, find_text, \
extract, scroll, wait, done. Nothing else is available to you.

YASAKLAR (forbidden — do not do these under any circumstance)
- Never invent or guess a value that is not present in the student data above.
- Never click the "Testi sıfırla" button.
- Never navigate outside student.exposureai.org.
- Never click "Kaydet" while any of the five fields is still empty.

SUCCESS CRITERION
The task is complete ONLY when the page shows the "Kaydedildi ✓" badge/state \
in the "Sandbox öğrenci profili" panel. Use find_text or extract to actually \
confirm that text is present after clicking Kaydet — do not call done just \
because the click itself succeeded.

RECOVERY
- If saving fails and the page shows a validation error, read the exact \
error message, fix only the field(s) it names, and try Kaydet again once.
- If a field cannot be filled because the required information is missing \
from the student data above, STOP and call done with success=false, stating \
clearly which field is missing. Never fabricate a value to work around it.
"""


def build_task() -> str:
    return TASK_TEMPLATE.format(profile_md=load_profile_md(), url=CHALLENGE_URL)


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
                "Stay strictly on student.exposureai.org. Never fabricate data "
                "that wasn't given to you in the task. Never click a reset / "
                "'sıfırla' control."
            ),
        )
        history = await agent.run()
        success = bool(history.is_successful())
        print("\nChallenge 1 sonucu:", "BAŞARILI ✓" if success else "BAŞARISIZ")
        return success
    finally:
        await browser.stop()


if __name__ == "__main__":
    asyncio.run(run())
