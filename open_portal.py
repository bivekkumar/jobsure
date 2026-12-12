"""Phase 1: open iimjobs in Chrome, already logged in.

First run: log in by hand in the browser window.
Later runs: the saved session is reused, so you should already be logged in.

Run:  python open_portal.py   (with the project's venv active)

In a normal terminal the script waits for you to press Enter. When there is no
keyboard input (for example the "!" prefix in Claude Code), it watches for the
login itself and closes the browser cleanly when done.
"""

import sys
import time

from playwright.sync_api import sync_playwright

from jobbot.browser import JobBotBrowserError, open_portal, is_logged_in, profile_dir

PORTAL = "iimjobs"
LOGIN_WAIT_SECONDS = 300  # non-interactive mode: how long to wait for a manual login
LINGER_SECONDS = 10  # non-interactive mode: how long to leave the window open once logged in


def ask(prompt: str) -> bool:
    """Wait for Enter. Returns False if there is no keyboard input to read."""
    try:
        input(prompt)
        return True
    except (EOFError, OSError):
        return False


def safe_logged_in(page) -> bool:
    try:
        return is_logged_in(page, PORTAL)
    except Exception:
        return False  # page was navigating; try again on the next poll


def wait_for_manual_login(page) -> bool:
    if ask("Press Enter here once you have logged in... "):
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(3_000)
        return safe_logged_in(page)

    print(f"No keyboard input available: watching for your login (up to {LOGIN_WAIT_SECONDS // 60} min)...")
    deadline = time.monotonic() + LOGIN_WAIT_SECONDS
    while time.monotonic() < deadline:
        if page.is_closed():
            return False
        time.sleep(3)
        if safe_logged_in(page):
            return True
    return False


def main() -> int:
    with sync_playwright() as pw:
        try:
            context, page = open_portal(pw, PORTAL)
        except JobBotBrowserError as exc:
            print(f"ERROR: {exc}")
            return 1

        print(f"Profile folder: {profile_dir(PORTAL)}")

        if safe_logged_in(page):
            print(f"Logged in to {PORTAL}")
        else:
            print(f"Not logged in to {PORTAL}. Please log in in the browser window.")
            if wait_for_manual_login(page):
                print(f"Logged in to {PORTAL}. Session saved for next time.")
            else:
                print(f"Still not logged in to {PORTAL}. Run the script again to retry.")

        if not ask("Press Enter to close the browser (this saves the session)... "):
            print(f"Closing the browser in {LINGER_SECONDS} seconds (this saves the session)...")
            time.sleep(LINGER_SECONDS)

        try:
            context.close()  # a clean close writes the session to disk
        except Exception:
            pass  # window was already closed by hand
    return 0


if __name__ == "__main__":
    sys.exit(main())
