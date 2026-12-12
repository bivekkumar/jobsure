"""Open a job portal in Chrome with a saved (persistent) login session.

The session lives in a browser profile folder under %LOCALAPPDATA%\\JobBot,
outside OneDrive and outside git, so login cookies stay on this laptop only.
"""

import os
import re
from pathlib import Path

from playwright.sync_api import BrowserContext, Error, Page, Playwright

# --- Portal settings (move to the YAML config in Phase 6) -------------------
PORTALS = {
    "iimjobs": {
        "home_url": "https://www.iimjobs.com/",
        # Shown only when logged out: the homepage has an inline login form.
        # Found with DevTools on Dec 9, 2026. "Recruiter Login" is ignored on purpose.
        "logged_out_signals": [
            ("button", re.compile(r"use password to login", re.I)),
            ("link", re.compile(r"^\s*register now", re.I)),
        ],
    },
}

PAGE_LOAD_TIMEOUT_MS = 45_000
SETTLE_MS = 3_000  # let the header finish rendering before checking login state


class JobBotBrowserError(RuntimeError):
    """A problem opening the browser, with a message meant for a person."""


def profile_dir(portal: str) -> Path:
    """One profile folder per portal, kept out of OneDrive and git."""
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    path = base / "JobBot" / "browser-profile" / portal
    path.mkdir(parents=True, exist_ok=True)
    return path


def open_portal(pw: Playwright, portal: str = "iimjobs") -> tuple[BrowserContext, Page]:
    """Launch Chrome with the portal's saved profile and go to its home page."""
    if portal not in PORTALS:
        raise JobBotBrowserError(f"Unknown portal '{portal}'. Known: {', '.join(PORTALS)}")
    settings = PORTALS[portal]

    try:
        context = pw.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir(portal)),
            channel="chrome",  # my installed Google Chrome
            headless=False,  # guardrail: never headless
            viewport=None,  # use the normal window size
        )
    except Error as exc:
        msg = str(exc)
        if "ProcessSingleton" in msg or "already in use" in msg or "lock" in msg.lower():
            raise JobBotBrowserError(
                f"The {portal} browser profile is already open. "
                "Close the other JobBot window first (one browser at a time)."
            ) from exc
        if "chrome" in msg.lower() and ("not found" in msg.lower() or "executable" in msg.lower()):
            raise JobBotBrowserError(
                "Google Chrome was not found. Install Chrome, or run "
                "'.\\venv\\Scripts\\python.exe -m playwright install chromium' "
                "and remove channel='chrome' in jobbot/browser.py."
            ) from exc
        raise

    page = context.pages[0] if context.pages else context.new_page()
    page.goto(settings["home_url"], wait_until="domcontentloaded", timeout=PAGE_LOAD_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_MS)
    return context, page


def is_logged_in(page: Page, portal: str = "iimjobs") -> bool:
    """Logged in means none of the portal's logged-out signals are visible."""
    for role, name in PORTALS[portal]["logged_out_signals"]:
        if page.get_by_role(role, name=name).filter(visible=True).count() > 0:
            return False
    return True
