"""Challenge 3 — Job Application Agent.

Goal      : Complete all 10 sandbox internship applications using
            data/job_profile.md, adapting to each company's different
            wording, field order and input types.
Input     : data/job_profile.md.
Login     : Manual — student completes the Magic Link login, agent reuses the
            same authenticated browser session (see browser.py).
Navigation: Beginner Track -> Agent Lab -> Job Application Agent
            ({LIST_URL}).
Tools     : navigate, click, input, select_dropdown, dropdown_options,
            find_text, extract, scroll, wait, done — nothing else.
Yasaklar  : Never invent data absent from job_profile.md (leave optional
            fields blank instead); never touch an already-"Completed" card;
            never click "Testi sıfırla"; never leave student.exposureai.org.
Success   : Both "Challenge Complete ✓" and "10 / 10 Applications Submitted"
            are visible — verified with find_text/extract.
Recovery  : This is driven by a Python loop, not a single long agent run —
            each round re-reads the live "Applications Completed X / 10"
            counter from the page and works exactly one remaining
            application. If the script is interrupted and rerun, it picks up
            wherever the portal's own state says it left off, so Completed
            applications are never redone.
"""

from __future__ import annotations

import asyncio

from browser_use import Agent
from pydantic import BaseModel

from . import config
from .browser import build_browser, build_tools, start_and_wait_for_login
from .llm import get_llm
from .profile_data import load_job_profile_md

LIST_URL = f"{config.AGENT_LAB_BASE_URL}/job-applications"
MAX_ROUNDS = 12  # 10 applications + a little slack for retries


class RoundResult(BaseModel):
    applications_completed_now: int
    all_ten_done: bool
    just_submitted_company: str | None = None
    blocked_reason: str | None = None


class FinalCheck(BaseModel):
    challenge_complete_message_seen: bool
    ten_of_ten_message_seen: bool


ROUND_TASK_TEMPLATE = """\
You are working through a SANDBOX list of 10 internship application forms on \
the Exposure AI Academy student portal (Agent Lab). This sandbox never sends \
anything anywhere and never touches the student's real applications.

GOAL FOR THIS ROUND
Skip anything already "Completed" and fully complete exactly ONE application \
that is still "Not Started". Then return to the list and report progress. If \
the list already shows 10/10 completed, do nothing except confirm that.

STUDENT JOB PROFILE (from job_profile.md — the ONLY source of truth for form \
answers):
---
{job_profile_md}
---

NAVIGATION
1. Go to {url}.
2. Read the "Applications Completed X / 10" counter.
3. If X is already 10, skip straight to reporting done \
(all_ten_done=true, applications_completed_now=10, just_submitted_company=null).
4. Otherwise, find the FIRST card whose status badge says "Not Started" (in \
the order shown on the page) and click its "Apply" link.

FILLING THE FORM
- Every company's form asks for similar information but with different \
wording, field order and input types (text, textarea, dropdown, checkbox \
group, radio) — read each label carefully, don't assume position or wording \
carries over from any other company.
- Fill each field using only the job profile data above, matching by \
MEANING, not by literal wording (e.g. "Current School" / "School" / "Which \
school do you attend?" are all the same field).
- If a field is optional (marked "(optional)" or clearly non-essential) and \
the matching information is absent from the job profile, leave it blank. \
Never invent a value — e.g. if there's no phone number or salary expectation \
in the profile, leave those fields blank.
- If a field is required and its information is genuinely absent from the \
job profile, stop working this form WITHOUT submitting it, and report \
blocked_reason describing exactly what's missing. Leave it "Not Started" for \
a human to check rather than guessing.
- Before submitting, re-check every value you entered against the job \
profile data above.

SUBMIT & VERIFY
- Click the submit button.
- Confirm the "Application Submitted ✓" message appears (use find_text or \
extract) before treating it as done.
- Navigate back to {url} and read the updated "Applications Completed X / 10" \
counter.

TOOLS AVAILABLE
navigate, click, input, select_dropdown, dropdown_options, find_text, \
extract, scroll, wait, done. Nothing else is available to you.

YASAKLAR (forbidden)
- Never invent information not present in the job profile data above.
- Never click "Testi sıfırla".
- Never navigate outside student.exposureai.org.
- Never open or touch a card that is already "Completed".
- Never work on more than one application in this round.

Call done reporting exactly this data:
- applications_completed_now: the counter value shown after this round (0-10)
- all_ten_done: true only if the counter reads 10/10
- just_submitted_company: the company you successfully submitted this round, \
or null if you submitted nothing (already 10/10, or blocked)
- blocked_reason: null unless you stopped because required data was missing \
from the job profile — then describe exactly what's missing
"""

FINAL_CHECK_TASK_TEMPLATE = """\
Go to {url}. Determine whether the page shows a completion message \
(something like "Challenge Complete ✓") and a full-count message (something \
like "10 / 10 Applications Submitted"). Use find_text and extract to check — \
do not click anything. Call done reporting:
- challenge_complete_message_seen: true only if you actually found a \
completion message on the page
- ten_of_ten_message_seen: true only if you actually found a 10/10 message \
on the page
"""

EXTEND_SYSTEM_MESSAGE = (
    "Stay strictly on student.exposureai.org. Never fabricate data that "
    "wasn't given to you in the task — leave optional fields blank instead. "
    "Never click a reset / 'sıfırla' control. Never touch an application "
    "card whose status is already Completed."
)


def _build_round_task(job_profile_md: str) -> str:
    return ROUND_TASK_TEMPLATE.format(job_profile_md=job_profile_md, url=LIST_URL)


def _build_final_check_task() -> str:
    return FINAL_CHECK_TASK_TEMPLATE.format(url=LIST_URL)


async def run() -> bool:
    browser = build_browser()
    await start_and_wait_for_login(browser)
    try:
        job_profile_md = load_job_profile_md()
        all_done = False

        for round_num in range(1, MAX_ROUNDS + 1):
            agent = Agent(
                task=_build_round_task(job_profile_md),
                llm=get_llm(),
                browser_session=browser,
                tools=build_tools(),
                output_model_schema=RoundResult,
                use_vision=config.USE_VISION,
                extend_system_message=EXTEND_SYSTEM_MESSAGE,
            )
            history = await agent.run()
            result = history.structured_output

            if result is None:
                print(f"Tur {round_num}: yapılandırılmış sonuç alınamadı, duruyorum.")
                break

            status = f"Tur {round_num}: {result.applications_completed_now} / 10 tamamlandı"
            if result.just_submitted_company:
                status += f" (az önce gönderildi: {result.just_submitted_company})"
            if result.blocked_reason:
                status += f" — DURDU: {result.blocked_reason}"
            print(status)

            if result.all_ten_done:
                all_done = True
                break
            if result.blocked_reason:
                # Missing required data — stop rather than loop forever asking the same question.
                break
        else:
            print(f"Maksimum tur sayısına ({MAX_ROUNDS}) ulaşıldı, duruyorum.")

        if not all_done:
            print("\nChallenge 3 sonucu: BAŞARISIZ (10/10 tamamlanamadı)")
            return False

        # Final verification round — separate agent call whose only job is to
        # confirm both success messages the brief requires, rather than
        # trusting our own counter reading.
        check_agent = Agent(
            task=_build_final_check_task(),
            llm=get_llm(),
            browser_session=browser,
            tools=build_tools(),
            output_model_schema=FinalCheck,
            use_vision=config.USE_VISION,
            extend_system_message=EXTEND_SYSTEM_MESSAGE,
        )
        check_history = await check_agent.run()
        check = check_history.structured_output

        success = bool(
            check and check.challenge_complete_message_seen and check.ten_of_ten_message_seen
        )
        print("\nChallenge 3 sonucu:", "BAŞARILI ✓" if success else "BAŞARISIZ (doğrulama mesajları görülemedi)")
        return success
    finally:
        await browser.stop()


if __name__ == "__main__":
    asyncio.run(run())
