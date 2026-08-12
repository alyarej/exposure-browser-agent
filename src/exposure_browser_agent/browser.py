"""Shared browser session, tool allow-list and the manual Magic Link login step.

Genel Kurallar (brief): the student does the Magic Link login by hand, the
agent reuses that same authenticated browser session afterwards, never
navigates outside student.exposureai.org, and only gets the browser tools it
actually needs for these challenges.
"""

from __future__ import annotations

import asyncio

from browser_use import Browser, Tools

from . import config

# Actions the challenge agents never need. Keeping the tool surface small is
# both the "gereksiz tool izinlerini kapat" rule from the brief and a safety
# net: the agent can't search the open web, open/close extra tabs, touch the
# filesystem, run arbitrary JS, or export files — none of that is needed to
# fill a form and read a success message.
EXCLUDED_ACTIONS = [
    "search",       # no open-web search — the agent must stay on the portal
    "upload_file",  # no file inputs in any of these challenges
    "switch",       # single tab only
    "close",        # single tab only
    "screenshot",   # not part of any success criterion
    "save_as_pdf",
    "write_file",   # profile data is injected into the task text, not read from disk by the agent
    "replace_file",
    "read_file",
    "evaluate",     # no arbitrary JS execution
]


def build_tools() -> Tools:
    return Tools(exclude_actions=EXCLUDED_ACTIONS)


def build_browser() -> Browser:
    """A single, visible Chromium session, locked to the portal's domain."""
    return Browser(
        headless=False,  # "Görünen Chromium" requirement
        allowed_domains=config.ALLOWED_DOMAINS,
        keep_alive=True,  # survives across multiple Agent() runs (needed for Challenge 3)
    )


async def start_and_wait_for_login(browser: Browser, *, start_url: str | None = None) -> None:
    """Open the portal and pause for the student to complete the Magic Link login by hand.

    The brief is explicit that a human must do the login — the agent only
    ever acts inside an already-authenticated session.
    """
    await browser.start()
    await browser.navigate_to(start_url or config.PORTAL_BASE_URL)
    print("\n" + "=" * 70)
    print("Tarayıcı açıldı. Lütfen Magic Link ile giriş yapmayı SEN tamamla.")
    print("Giriş bittiğinde (Agent Lab sayfalarına erişebiliyorsan) bu")
    print("terminale dönüp Enter'a bas — agent bu noktadan devam edecek.")
    print("=" * 70)
    await asyncio.to_thread(input, "Giriş tamamlandı, devam etmek için Enter'a bas... ")
