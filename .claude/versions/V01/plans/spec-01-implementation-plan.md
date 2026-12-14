# Phase 1 Implementation Plan — Open the portal already logged in

Dec 9, 2026 · Source: `Ideation.md`, `phase-01.md`

## Goal

A script that opens Chrome on iimjobs with my session already saved. The first run, I log in by hand; every later run reuses that session.

**Done when:** I close the browser, rerun the script, and I'm still logged in.

## Where things stand

| Item | Status |
| --- | --- |
| Python | 3.12.10 in `venv\` (meets the 3.11+ requirement) |
| Playwright | 1.65.3 installed in `venv\` |
| `requirements.txt` | Lists `playwright` and `chromium`. `chromium` is not a pip package, so it should be removed (browsers are installed with `playwright install`, not pip). |
| Git | The repo root is `C:\Users\Bivek`, not this project folder. Anything in this folder that is not ignored could be committed. |
| Project location | Inside OneDrive (`OneDrive\Desktop\Job_Agent`), so every file here is synced to the cloud. |

The last two rows decide where the browser profile goes (see Design decision 1).

## Design decisions

### 1. Keep the browser profile outside OneDrive and outside git

The browser profile folder holds my login cookies. If it sits inside this project folder, OneDrive uploads it to the cloud, which breaks the guardrail "keep the browser profile folder on my laptop only; never upload or share it."

- Store the profile at `%LOCALAPPDATA%\JobBot\browser-profile\iimjobs` (for example `C:\Users\Bivek\AppData\Local\JobBot\browser-profile\iimjobs`). That folder is not synced and is not in this project.
- One profile folder per portal, so hirist gets its own folder in Phase 6 and the two sessions don't interfere.
- Still add a `.gitignore` in this project that ignores `browser-profile/`, `*.db`, `*.csv`, `.env`, `logs/`, and `venv/`, as a second line of defence.

### 2. Use a persistent context, not a saved-cookies file

Playwright offers two ways to keep a session:

| Option | How it works | Choice |
| --- | --- | --- |
| `launch_persistent_context(user_data_dir=...)` | A full Chrome profile on disk: cookies, local storage, and settings survive between runs, just like normal Chrome | **Use this** |
| `storage_state="state.json"` | Exports cookies and local storage to a JSON file and loads them into a fresh context | Not used: an extra file holding secrets, and it does not save everything a site may rely on |

Neither stores my password. The portal issues a session cookie after I log in by hand; the script reuses that cookie until it expires. If the cookie leaks it can be revoked by logging out, while a leaked password cannot be taken back as easily. That is the "Learn" item for this phase.

### 3. Real Chrome, visible window

- Launch with `channel="chrome"` so it uses my installed Google Chrome, which matches the "opens Chrome" goal and looks like a normal browser. Fall back to Playwright's bundled Chromium (`playwright install chromium`) only if Chrome is not installed.
- `headless=False` always, per the guardrail "no headless mode."
- Use a dedicated profile folder, never my everyday Chrome profile: Chrome does not allow automation on the default profile, and I don't want JobBot touching my personal browsing.
- One browser at a time. If the profile is already open (the folder is locked), print a clear message instead of a stack trace.

### 4. Check login state in the script, not only by eye

The "Done when" test should not rely on me remembering what the page looked like. The script checks whether I'm logged in and prints the result:

- **Logged out:** a visible "Login" link or button in the page header.
- **Logged in:** that link is gone, and a profile or account element is present.

The exact text and elements come from inspecting iimjobs in Chrome DevTools during the build (step 4 below), and are kept as constants at the top of the script so Phase 6 can move them into the YAML config.

## Files for this phase

```
Job_Agent/
├── .gitignore              new: ignore profile, data, secrets, venv
├── requirements.txt        fix: remove "chromium"
├── jobbot/
│   ├── __init__.py         new: empty
│   └── browser.py          new: open_portal() — reusable in later phases
└── open_portal.py          new: Phase 1 entry point
```

Browser profile (not in the project): `%LOCALAPPDATA%\JobBot\browser-profile\iimjobs\`

`browser.py` holds the reusable part, because Phases 2 to 5 all start by opening a logged-in browser. `open_portal.py` is the small script I run for this phase.

## Build steps

### Step 1 — Clean up the setup (10 min)

1. Remove `chromium` from `requirements.txt`; pin Playwright: `playwright==1.65.3`.
2. Confirm Chrome is installed; if not, run `.\venv\Scripts\python.exe -m playwright install chromium`.
3. Create `.gitignore` as in Design decision 1.

### Step 2 — Write `jobbot/browser.py` (30 min)

One function, `open_portal(portal="iimjobs")`, that:

1. Builds the profile path under `%LOCALAPPDATA%\JobBot\browser-profile\<portal>` and creates it if missing.
2. Calls `playwright.chromium.launch_persistent_context(user_data_dir=..., channel="chrome", headless=False, viewport=None)`. `viewport=None` lets the window use its normal size instead of a fixed one.
3. Reuses the first open tab (`context.pages[0]`) instead of opening a second one.
4. Goes to `https://www.iimjobs.com/` and waits for the page to load.
5. Returns the context and page.

Handle two errors with plain messages: Chrome not found (suggest the Chromium fallback) and profile already in use (close the other JobBot window first).

### Step 3 — Write `open_portal.py` (20 min)

1. Call `open_portal("iimjobs")`.
2. Run the login check (Step 4) and print either `Logged in to iimjobs` or `Not logged in — please log in in the browser window`.
3. If not logged in, wait while I log in by hand (use `page.pause()` or wait for Enter in the terminal), then check again and print the result.
4. Keep the browser open until I press Enter in the terminal, then close the context cleanly. A clean close matters: it is what writes the session to disk.

### Step 4 — Find the login indicators with DevTools (20 min)

1. Open iimjobs logged out (the fresh profile from the first run is logged out).
2. In DevTools, find the header's Login link: note its text and a stable way to find it (prefer text or role, such as `get_by_role("link", name="Login")`, over long CSS paths).
3. After logging in, find an element that only appears when logged in (profile menu, my name, "My Applications").
4. Put both in constants at the top of `browser.py` and write `is_logged_in(page) -> bool`.

### Step 5 — First run and manual login (10 min)

1. Run `.\venv\Scripts\python.exe open_portal.py`.
2. Script reports "Not logged in." Log in by hand in the window (OTP or password, whatever iimjobs asks).
3. Script reports "Logged in." Press Enter to close.

### Step 6 — Run the "Done when" test (10 min)

See Test plan below.

## Test plan

| # | Test | Expected result |
| --- | --- | --- |
| 1 | First run with an empty profile | Chrome opens on iimjobs; script prints "Not logged in" |
| 2 | Log in by hand, press Enter | Browser closes cleanly; profile folder now has files in it |
| 3 | **Rerun the script** | Chrome opens on iimjobs already logged in; script prints "Logged in to iimjobs" with no action from me. **This is the Phase 1 pass condition.** |
| 4 | Restart the laptop, rerun | Still logged in |
| 5 | Run the script twice at once | Second run prints "profile already in use" instead of crashing |
| 6 | `git status` from the project folder | Nothing from the profile folder appears; only code files are listed |
| 7 | Check the project folder in OneDrive | No browser profile files are inside it |

Phase 1 is done when tests 1 to 3 pass. Tests 4 to 7 confirm the guardrails.

## Risks for this phase

| Risk | Guardrail |
| --- | --- |
| Session expires after some days or weeks | Expected. The script detects "Not logged in" and asks me to log in again; nothing breaks. Note how long a session lasts, since it matters for the Phase 7 morning run. |
| iimjobs asks for OTP or CAPTCHA on login | I log in by hand, so this is fine. The script never types my credentials. |
| Closing the window with the X instead of Enter | The session usually still saves, but press Enter where possible so the context closes cleanly. |
| Login check gives the wrong answer after a site change | Keep the indicators as named constants in one place, and confirm by eye on the first few runs. |

## Out of scope for Phase 1

- hirist (Phase 6; the code is built per-portal so adding it is a new profile folder and URL)
- Reading search pages or collecting jobs (Phase 2)
- The YAML config file (Phase 6); constants at the top of `browser.py` are enough for now

## Time estimate

About 1.5 to 2 hours, one evening, in line with the ideation plan.
