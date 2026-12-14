# Implementation Plan: Phase 2 — Read job alert emails

**Source spec:** `phase-02.md` (revised Dec 10, 2026; replaces an earlier web-scraping version, since deleted), with context from `Ideation.md` and `phase-01-implementation-plan.md`
**Plan date:** Dec 10, 2026
**Assumed team:** One developer (me) on the Windows 11 laptop, using the existing `venv\` (Python 3.12.10), working evenings. Not stated; assumed from `Ideation.md`.
**Replaces:** an earlier web-scraping plan (deleted)

## 1. Summary

Phase 2 no longer reads iimjobs search pages. The iimjobs terms of use (https://www.iimjobs.com/terms/, read Dec 10, 2026, no effective date shown) exclude robots from "crawling the website and scraping content", restrict downloading and duplicating material, and bar deep links without consent. Instead, iimjobs sends me job alert emails; I save them by hand as `.eml` files in a local folder, and a new offline script, `read_alerts.py`, parses them with Python's standard library and prints one deduplicated list of jobs. The script makes **no network requests at all**: it does not follow, resolve or unshorten any link. I open jobs by hand.

Nobody has seen an alert email yet, so the first stage is to set up alerts and study a real sample, and much of the parser design depends on what that sample shows (Section 4, decision table). Some of the uncommitted web-scraping code is reused: the `Job` type, link parsing and the merge/title helpers. The rest is deleted.

The plan has 3 stages and 11 tasks. It needs about 5 to 6 hours of work, but 1 to 2 weeks of calendar time: alerts have to start arriving, and reaching 20 jobs may take several emails.

"Stage" is used below instead of "phase" so it does not clash with the project's Phases 0 to 7.

## 2. Requirements

### Functional
- FR-1: Turn on iimjobs job alerts for my searches.
- FR-2: Save each alert email by hand as a `.eml` file into `%LOCALAPPDATA%\JobBot\inbox\iimjobs`, outside OneDrive and git.
- FR-3: The script reads every saved email in that folder.
- FR-4: Pick out each job's title.
- FR-5: Pick out each job's link.
- FR-6: Pull out the job ID **if the email has one**.
- FR-7: Remove duplicates across emails.
- FR-8: Print the list.
- FR-9 (Done when): From emails saved over a few days, print 20 or more different jobs; for 3 emails, every job visible in the email appears exactly once and nothing else does; the run makes no network requests.

### Non-functional
- NFR-1: **No automated requests to iimjobs, or anywhere else.** The script never opens, follows, resolves or unshortens links, tracking redirects included, and never loads remote images. Opening jobs is done by hand. (Coordinator constraint; iimjobs terms.)
- NFR-2: **Email content is untrusted input.** Parse it without rendering, cap file sizes, skip malformed files, accept only links on expected hosts, and strip control characters before printing.
- NFR-3: **Data stays local.** Saved emails live outside OneDrive and git; real samples are never committed or copied into tests; links that may carry login tokens are never printed or stored in full. (`Ideation.md` principle 5.)
- NFR-4: **Reusable output.** Return `list[Job]` that Phase 3 can store; keep portal-specific values (sender, link pattern, hosts) as named constants so Phase 6 can move them into YAML.
- NFR-5: **Learning outcome.** Understand email structure (headers, MIME parts, HTML and plain text), standard-library HTML parsing, and handling untrusted input (spec "Learn").
- NFR-6: **Fail loudly on format change.** If an alert email yields 0 jobs, say so clearly and exit with a non-zero code (`Ideation.md` risk "Page layout changes", applied to emails).

### Constraints & out of scope
- C-1: iimjobs only; hirist is Phase 6.
- C-2: Manual `.eml` saving only. Automatic mailbox access (IMAP, Gmail API, Outlook API) is a later, separate decision that needs my approval. Which email provider receives the alerts is not confirmed.
- C-3: Do not invent the email format: the parser is written only after a real sample is studied (T-1.3).
- C-4: No storage or cross-run tracking (Phase 3), no scoring (Phase 4), no applying (Phase 5), no scheduling (Phase 7).
- C-5: Stack: Python 3.12 standard library (`email`, `html.parser`, `re`, `urllib.parse`). No new runtime dependency unless the sample forces one (for example `.msg` files, Q-3). `pytest` stays a dev dependency.
- C-6: `Ideation.md` is not edited in this phase; knock-on effects are listed as open questions (Q-10 to Q-14).

## 3. Assumptions & open questions

| # | Question / gap | Assumption used in this plan | Owner |
|---|---|---|---|
| Q-1 | Which searches become alerts? (`Ideation.md` "Decide before Phase 2", still unticked.) | 1 or 2 alerts, set up by hand on iimjobs in my normal browser: senior AI product titles, my experience band and locations, daily frequency if offered. | Bivek |
| Q-2 | Does iimjobs offer job alerts by email, how often, and how many jobs per email? | Yes, daily or more often, several jobs per email. If alerts don't exist or hold only 1 job each, stop and decide again (decision table, last rows). | Found in T-1.1 / T-1.3 |
| Q-3 | Which mailbox and mail client receive the alerts, and how do I save an `.eml` from them? (Gmail web: "Download message"; Outlook.com web: "Download"; **Outlook desktop saves `.msg` by default, not `.eml`**.) | Whatever the iimjobs account's email address is; saved through the web client as `.eml`. If only `.msg` is possible, decide between a small dependency (`extract-msg`) and saving another way. | Bivek |
| Q-4 | Email format: sender address, subject, HTML or plain text, link shape, job ID present or not, extra links (recommended jobs, unsubscribe, footer). | **Unknown. No assumption about the format.** T-1.3 records it; Section 4's decision table says what changes for each outcome. | Found in T-1.3 |
| Q-5 | If links are tracking redirects with the real iimjobs URL inside as a readable parameter, may the script **decode it offline** (string handling only, no request)? This is not a network request, but it is close to "resolve". | **No**, until I approve it. Without approval, the job ID comes only from visible text or a direct link; otherwise the job has no ID. | Bivek |
| Q-6 | Jobs with no ID: what is the duplicate key? | `job_id` when present; otherwise a key made from normalised title + company (if the email shows company). Phase 3 needs to know this (Q-11). | Bivek (confirm after T-1.3) |
| Q-7 | Do alert links carry personal or auto-login tokens in their query strings? Many alert emails do. | Treat every query string as a secret: never print or store it; print only host and path, or no link at all. Treat the inbox folder like the browser profile: local only. | Found in T-1.3 |
| Q-8 | Does reading my own alert emails fit the iimjobs terms? The emails are sent to me by iimjobs; parsing them locally is not crawling the website. The terms also restrict "duplicate, download publish, modify and distribute material". | Personal, local, non-redistributed use of emails sent to me is acceptable. This is my reading, not legal advice; I confirm it. Sending job text to the Claude API (Phase 4B) is a separate question (Q-12). | Bivek |
| Q-9 | Should Phase 1's scripted opening of iimjobs (`open_portal.py`, Playwright, saved logged-in profile in `%LOCALAPPDATA%\JobBot\browser-profile\iimjobs`) stay at all? It is automated access to the site, even without scraping. | It stays in the repo **unused and not run** during Phase 2. Decide before Phase 4: keep it for a narrowly defined use, or retire it (delete the code, log out, delete the profile folder). | Bivek |
| Q-10 | Can alerts meet the `Ideation.md` goal "never miss a fitting role posted in the last 24 hours"? Alerts may be delayed, capped or filtered differently from search. | Unknown. Keep the weekly hand spot-check from the `Ideation.md` metrics and compare it with what alerts delivered. | Bivek |
| Q-11 | **Knock-on, Phase 3 (tracker):** it dedupes by job ID and stores the URL. Without IDs, or with tracking URLs that can't be stored (Q-7), the table key and URL column change. | Phase 3 uses the Q-6 key and stores the email's Message-ID and date as the source instead of a URL if needed. | Bivek (before Phase 3) |
| Q-12 | **Knock-on, Phase 4 (scoring):** "Open each new job and read its description" means the script fetching job pages, which NFR-1 forbids. | Score on what the email contains (title, company, experience, location), or on descriptions I paste or save by hand. Whether sending job text to the Claude API fits the terms is part of the decision. | Bivek (before Phase 4) |
| Q-13 | **Knock-on, Phase 5 (assisted apply):** the script clicking Apply is automated interaction with the site. | Probably becomes: the script shows the shortlist, I open each job myself in my normal browser and apply by hand, and the script records the result. Needs a decision, together with Q-9. | Bivek (before Phase 5) |
| Q-14 | **Knock-on, Phases 6 and 7:** hirist needs its own terms check and its own alert format (may differ). An unattended 8:30 am run needs emails to land in the folder by themselves, which means mailbox access (C-2), or the manual save stays a daily step. | Check hirist's terms before Phase 6. For Phase 7, decide on mailbox access separately, with my approval. | Bivek (before Phases 6 and 7) |
| Q-15 | Keep the abandoned web-scraping code for reference? | No. Decided Dec 10, 2026: the code, its archive branch and the old spec and plan were deleted. | Bivek (decided) |
| Q-16 | Team and environment not given. | Single developer, Windows 11, existing `venv\`. | — |

## 4. Technical approach

### Where the code is today

**Update, Dec 10, 2026:** the T-2.1 cleanup is done (uncommitted): `jobbot/jobs.py` and `tests/test_jobs.py` are in place (18 tests pass) and the scraping code is deleted. The table below records the state before it.

Phase 1 is committed (`8fc6812`). The git root is `C:\Users\Bivek`, not this folder, and the folder is synced by OneDrive. The superseded Phase 2 web-scraping work is **written but uncommitted**, and has never run against the live site:

| File | State | What it holds | Decision |
|---|---|---|---|
| `jobbot/search.py` | new, untracked | `Job` dataclass, `parse_job_link()`, `clean_title()`, `GENERIC_LINK_TEXTS`, `merge_links()`, `to_jobs()` (pure); `collect_job_links()`, `load_all_results()`, `read_search_page()`, scroll and pacing constants, `JobBotSearchError` (Playwright) | **Split.** Move the pure helpers to a new `jobbot/jobs.py` with no Playwright import. Delete everything that drives the browser, then delete the file. |
| `tests/test_search.py` | new, untracked | 14 passing tests of the pure helpers | **Keep.** Rename to `tests/test_jobs.py` and change the import. All 14 should still pass unchanged. |
| `read_search.py` | new, untracked | Phase 2 scraping entry point, debug screenshot | **Delete.** Reuse one line: `sys.stdout.reconfigure(errors="replace")` for Windows console output. |
| `jobbot/browser.py` | modified | +10 lines: `search_urls`, `job_link_re`, `load_more_text`, `results_scope` | **Revert** to the committed Phase 1 version (`git checkout -- jobbot/browser.py`). `job_link_re` moves to `jobs.py`. |
| `jobbot/console.py` | new, untracked | `ask()`, `safe_logged_in()`, `wait_for_manual_login()` moved out of `open_portal.py` | **Delete.** The only second caller was `read_search.py`. The email script needs no browser, login check or Enter prompt, and Phase 1's future is open (Q-9). Bring it back if a second browser script ever exists. |
| `open_portal.py` | modified | Only the import refactor for `console.py` | **Revert** (`git checkout -- open_portal.py`). It goes back to the committed, tested Phase 1 version. |
| `requirements-dev.txt` | new, untracked | `-r requirements.txt`, `pytest` | **Keep.** |
| `requirements.txt` | unchanged | `playwright==1.65.3` | Keep while Phase 1 code stays (Q-9). Phase 2 itself does not import Playwright. |

Reuse caveats:
- `parse_job_link()` does not check the host, so `https://evil.example/j/x-1` counts as a job. It needs a host allowlist (T-2.1), because email links are untrusted and I may click what the script prints.
- `merge_links()` takes `(href, text)` pairs, which is exactly what an HTML anchor parser produces, so it fits email input directly.
- `Job.url` assumes a clean, direct URL. That may not hold for emails (Q-5, Q-7).

### Decision table: what the first real sample changes

T-1.3 fills in the "Sample shows" column. Every row is a possibility, not an assumption.

| If the sample shows... | Then the plan does this |
|---|---|
| Direct links `https://www.iimjobs.com/j/<slug>-<id>` | Reuse `parse_job_link()` and `job_link_re` as they are; the ID comes from the link; print the clean URL (no query string). |
| Tracking redirects (another host, or an iimjobs click-tracking path) with the target URL readable inside a parameter | Do not decode until Q-5 is approved. Meanwhile the ID comes from visible text if present; otherwise there is no ID and the Q-6 key is used. Print title and company, and say "open from the email". |
| Opaque tracking redirects (target not visible) | No ID from links. Dedupe by the Q-6 key; don't print the link; open jobs from the email by hand. |
| A visible job ID or code in the text | Parse it from the job card's text with a regex constant. |
| Query strings with tokens (`token=`, `auth`, long random values) | Never print or keep query strings (already the default); add a note to the `.gitignore` comment; consider the inbox folder as sensitive as the browser profile. |
| HTML where titles are not inside the link (for example table cells next to an "Apply" link) | Group text by job card (table row or block) instead of by anchor. Raises T-2.2 from S to M (+1 to 2 hours). |
| Plain text only | Parse URLs and lines from the text part with regex; titles from the line before each link. |
| Extra sections: "Recommended", "Similar jobs", unsubscribe, footer | Unsubscribe, settings and footer links are excluded by host/path rules. Recommended jobs **are** jobs: include them and record which section they came from, if the HTML marks it. Decide whether they count toward Done-when (assumption: yes). |
| 1 job per email, or a weekly digest | Done-when needs about 20 emails or several weeks: revisit the alert criteria or frequency with me before building further. |
| No alert feature, or no email arrives within 3 days | Stop Phase 2 and decide again with me (for example hirist alerts, or a manual list). Do not fall back to scraping. |

### Architecture / components

```
Job_Agent/
├── jobbot/
│   ├── __init__.py
│   ├── browser.py        revert to Phase 1 (committed) version
│   ├── jobs.py           new: Job, parse_job_link (with host allowlist), clean_title, merge_links, to_jobs, JOB_LINK_RE
│   └── alerts.py         new: read .eml files and turn them into jobs (standard library only)
├── tests/
│   ├── test_jobs.py      renamed from test_search.py (14 tests) + host tests
│   ├── test_alerts.py    new: parser tests on synthetic emails, with sockets blocked
│   └── fixtures/
│       └── synthetic_alert.eml   new: hand-written, fake jobs, copies the STRUCTURE of the real sample only
├── open_portal.py        revert to Phase 1 (committed) version
├── read_alerts.py        new: Phase 2 entry point
├── requirements.txt      unchanged
├── requirements-dev.txt  kept
└── .gitignore            add *.eml, *.msg, with !tests/fixtures/*.eml
```

Deleted: `jobbot/search.py`, `jobbot/console.py`, `read_search.py`.
Outside the project: `%LOCALAPPDATA%\JobBot\inbox\iimjobs\*.eml` (real emails; not synced, not in git).

Flow of `read_alerts.py`:

1. Find `*.eml` in the inbox folder (or `--folder`). If the folder is missing or empty, print how to save an alert as `.eml` and where, then exit 1.
2. For each file (skip files over `MAX_EML_BYTES = 5_000_000`): parse with `email.parser.BytesParser(policy=email.policy.default)`; skip with a warning if the parse fails or the sender is not the expected alert sender (constant from T-1.3).
3. Take the HTML body (`msg.get_body(preferencelist=("html", "plain"))`). Never render it and never fetch images. Extract `(href, text)` pairs with an `html.parser.HTMLParser` subclass (plus card grouping if the decision table requires it).
4. Turn the pairs into jobs with `jobs.merge_links()` and `to_jobs()`, using the allowed hosts, the link regex and the Q-6 fallback key. Process emails oldest first by `Date` header, so first-seen order is stable.
5. Print a numbered list: ID (or `-`), title, company if present, and the clean link or "open from email" (Q-7), with control characters stripped. Then a summary: `Read 6 emails (1 skipped), 58 job links, 31 different jobs`.
6. Exit 0; exit 2 if any alert email gave 0 jobs (format may have changed), naming the file.

### Data model

No storage yet. `Job` stays `frozen` with `portal`, `job_id`, `title`, `url`, changed **only as the sample requires**: `job_id: str | None`; `url` may be `None` when links are not safe to show; optional `company` if the email shows it; `source` (file name and email date) for the Done-when check and for Phase 3. Do not add fields the email does not have.

### Key decisions

1. **Manual `.eml` files, not mailbox access.** No credentials, no OAuth, no provider lock-in, and it works offline. Rejected for now: IMAP or Gmail API. It needs my approval and stored credentials, and the provider isn't confirmed (C-2).
2. **Standard library only.** `email` and `html.parser` handle MIME and HTML without rendering or remote loading. Rejected: BeautifulSoup (adds a dependency for little gain at this size); opening emails in a browser engine (would load remote images and trackers, which are network requests).
3. **No link resolution of any kind.** Redirects are never followed and offline decoding waits for Q-5. This rules out every network side effect, including tracking pixels and click logging.
4. **Host allowlist plus "no query strings" on output.** Email links are untrusted and may hold tokens, and I may click what is printed.
5. **Synthetic test fixtures only.** A real email holds my name, address and possibly tokens; tests use a hand-written email that copies only the structure.
6. **Delete the scraping code rather than park it.** No copy is kept (Q-15), so nobody runs it by accident.

## 5. Workflow diagram

How one run works once Phase 2 is built. Dashed boxes are done by hand; everything else is the script, offline. Details that depend on the real sample (Section 4, decision table) may change after T-1.3.

```mermaid
flowchart TD
    subgraph byhand["By hand"]
        alerts["Set up iimjobs job alerts, once<br/>T-1.1"]:::manual
        mail[/"Alert email arrives in my mailbox"/]
        save["Save the email as .eml<br/>T-1.2"]:::manual
        alerts --> mail --> save
    end

    inbox[("%LOCALAPPDATA%\JobBot\inbox\iimjobs")]
    save --> inbox

    run(["Run read_alerts.py<br/>T-3.1"]):::manual
    run --> find{"Any .eml files<br/>in the folder?"}
    inbox --> find
    find -- "no, or folder missing" --> howto["Print how and where to save<br/>exit 1"]
    find -- yes --> next["Take the next file, oldest first<br/>read_alert_folder · T-2.2"]

    next --> load{"Under 5 MB and<br/>parses as an email?<br/>load_eml"}
    load -- no --> skip["Warn and skip"]
    load -- yes --> sender{"From the alert sender?<br/>is_alert"}
    sender -- no --> skip
    sender -- yes --> links["Read links and text from the body<br/>HTML, else plain text<br/>extract_links"]
    links --> jobs["Keep job links, merge duplicates<br/>jobs_from_email, merge_links · T-2.2, T-2.3"]
    jobs --> zero{"Any jobs in<br/>this email?"}
    zero -- no --> flag["Note the file name:<br/>format may have changed"]
    zero -- yes --> more{"More files?"}
    skip --> more
    flag --> more
    more -- yes --> next

    more -- no --> out[/"Print numbered jobs and summary<br/>T-3.1"/]
    out --> any{"Did any alert email<br/>give 0 jobs?"}
    any -- no --> ok(["Exit 0"])
    any -- yes --> bad(["Name the files, exit 2"])
    ok --> open["Open a job myself<br/>from the link or the email"]:::manual
    bad --> open

    classDef manual stroke-dasharray: 5 5
```

| Step | What happens | Input → output | On failure | Tasks |
|---|---|---|---|---|
| Set up alerts | Create alerts on iimjobs, once | Search criteria → alert emails | No alerts, or none in 3 days: stop and re-plan | T-1.1 |
| Save the email | Save each alert into the inbox folder | Email → `.eml` file | Client saves only `.msg`: sort out an export first (Q-3) | T-1.2 |
| Find files | List `*.eml` in the inbox or `--folder` | Folder → files | Missing or empty: print instructions, exit 1 | T-3.1 |
| Load and check | Size cap, parse, sender check | File → message | Warn and skip the file | T-2.2 |
| Extract | Read links and text without rendering or loading anything remote | Message → `(href, text)` pairs | No jobs: flag the file | T-2.2 |
| Build jobs | Allowed hosts only, drop query strings, remove duplicates across emails | Pairs → `list[Job]` | Non-job and foreign links are ignored | T-2.1, T-2.2, T-2.3 |
| Print | Numbered list and summary | `list[Job]` → console | Any alert email with 0 jobs: exit 2 | T-3.1 |
| Open a job | I open it by hand | Printed link or email → browser | — | — |

## 6. Phases & tasks

Estimates use the skill's scale (S is up to a day; every task here is S or M), with expected hours in brackets. Stage 1 has calendar waits that cost no work time.

### Stage 1 — Get a real sample (goal: one real alert email saved locally and its structure written down)

| ID | Task | Covers | Depends on | Est. | Acceptance criteria |
|---|---|---|---|---|---|
| T-1.1 | **Set up iimjobs job alerts by hand** in my normal browser (not the Playwright profile): choose criteria (Q-1), the most frequent schedule offered, and note which email address they go to (Q-3). Note whether alerts exist and any per-email job limit (Q-2). | FR-1 | — | S (0.5 h, then wait 1 to 3 days) | At least one alert is active; criteria, frequency and receiving address are written down. If no alert feature exists, stop and go to the last decision-table row. |
| T-1.2 | **Create the local inbox and save the first alert.** Create `%LOCALAPPDATA%\JobBot\inbox\iimjobs`; save the first alert email as `.eml` from the mail client (Q-3); confirm the path is not under OneDrive. | FR-2, NFR-3 | T-1.1 | S (0.25 h) | A `.eml` file exists in the folder and opens in a text editor; nothing was saved inside the project folder. |
| T-1.3 | **Study the sample offline** in a text editor (not a browser, so no remote images load). Record: From address and domain, subject pattern, MIME parts, jobs per email, the fields shown per job, link shape and host, whether a job ID is visible (link or text), whether query strings look like tokens (Q-7), and which links are not jobs. Fill in the decision table; settle Q-4 and Q-6, and raise Q-5 if needed. Write the findings as dated comments beside the constants in `alerts.py` and `jobs.py`, **describing** structure without pasting personal content or real URLs. | FR-4, FR-5, FR-6, NFR-2, NFR-5 | T-1.2 | S (0.75 h) | Every row of the decision table is marked "applies" or "doesn't apply"; sender, hosts and link regex values are chosen; nothing personal is copied into the repo. |

### Stage 2 — Clean up and build the parser (goal: `jobbot/alerts.py` turns synthetic and real emails into jobs, with tests passing and no network)

| ID | Task | Covers | Depends on | Est. | Acceptance criteria |
|---|---|---|---|---|---|
| T-2.1 | **Clean up the scraping code** (can be done while waiting for the first email). (a) Done Dec 10, 2026; no archive kept (Q-15). (b) `git checkout -- jobbot/browser.py open_portal.py`. (c) Create `jobbot/jobs.py` with `Job`, `parse_job_link`, `clean_title`, `GENERIC_LINK_TEXTS`, `merge_links`, `to_jobs` and `JOB_LINK_RE`, with no Playwright import. Add an `allowed_hosts` check to `parse_job_link`. (d) Delete `jobbot/search.py`, `jobbot/console.py`, `read_search.py`. (e) Rename the tests to `tests/test_jobs.py`, fix the import, and add a foreign-host test. | NFR-1, NFR-4 | — | S (0.75 h) | `git diff` against `8fc6812` shows no changes to `browser.py` or `open_portal.py`; `open_portal.py` still runs if Phase 1 is kept (not run in this phase); 15 tests pass; `jobbot/jobs.py` imports nothing from `playwright`. |
| T-2.2 | **Write `jobbot/alerts.py`**: `load_eml(path)` (size cap, `BytesParser(policy=default)`, returns `None` with a warning on failure); `is_alert(msg)` (sender check, constants from T-1.3); `extract_links(msg)` (`HTMLParser` subclass collecting `href` and the text inside each `<a>`, nested tags included; plain-text fallback); `jobs_from_email(msg)` (reuses `merge_links`, plus the decision-table rules for IDs, tokens and card grouping); `read_alert_folder(folder)` returning `(jobs, report)`, oldest email first. No imports of `urllib.request`, `http`, `socket`, `requests` or `playwright`. | FR-3, FR-4, FR-5, FR-6, FR-7, NFR-1, NFR-2, NFR-6 | T-1.3, T-2.1 | S–M (1.5 h; +1 to 2 h if card grouping is needed) | On the real sample, the job count and titles match the email as seen in the mail client; T-2.4 passes. |
| T-2.3 | **Adjust `Job` and the duplicate key** to what the sample showed (Q-6): `job_id` optional, fallback key, optional `company`, `source`. Update `to_jobs` and the tests. | FR-6, FR-7, NFR-4 | T-1.3, T-2.1 | S (0.5 h) | Two emails listing the same job (with or without an ID) give one entry; existing tests still pass. |
| T-2.4 | **Write tests** in `tests/test_alerts.py` with a hand-written `tests/fixtures/synthetic_alert.eml` (fake jobs; real structure from T-1.3; `example.com`-style addresses). An autouse fixture **blocks `socket.socket`** so any network attempt fails the test. Cover: anchors with nested tags; non-job, unsubscribe and foreign-host links ignored; plain-text fallback; wrong sender skipped; malformed and oversized files skipped; duplicates across two emails; query strings never in output; control characters and ANSI escapes stripped from titles; an alert email with 0 jobs gives exit code 2. | NFR-1, NFR-2, NFR-3, NFR-6 (testing) | T-2.2, T-2.3 | S (1 h) | `.\venv\Scripts\python.exe -m pytest -q` passes offline; the fixture holds no real personal data or real URLs with tokens. |

### Stage 3 — Script, guardrails and the Done-when test (goal: Phase 2 passes on real emails)

| ID | Task | Covers | Depends on | Est. | Acceptance criteria |
|---|---|---|---|---|---|
| T-3.1 | **Write `read_alerts.py`**, following the Section 4 flow: `--folder` option, `sys.stdout.reconfigure(errors="replace")`, numbered list, summary line, exit codes 0/1/2, a plain message for a missing or empty folder (with instructions for saving `.eml`), no stack traces on bad files. Docstring: how to save an alert as `.eml`, where the folder is, what to check when 0 jobs come out. | FR-3, FR-8, NFR-5, NFR-6 | T-2.2, T-2.3 | S (0.75 h) | Runs on the real folder; a deliberately broken `.eml` is skipped with a warning; an empty folder gives the instructions and exit 1. |
| T-3.2 | **Guardrails:** add `*.eml` and `*.msg` to `.gitignore` with an exception `!tests/fixtures/*.eml`; confirm the inbox folder is outside `OneDrive`; run `git status` from the project folder. | NFR-3 | T-2.4 | S (0.25 h) | Copying a test `.eml` into the project root does not show in `git status`; the fixture does; no real email exists anywhere under the project folder. |
| T-3.3 | **Collect emails and run the Done-when test** (Section 7, E1 to E5) once 20 or more different jobs have arrived. Save each new alert as it comes in. | FR-9 | T-3.1, T-3.2 | S (0.5 h work; 3 to 10 days of waiting) | All E checks pass. |
| T-3.4 | **Wrap-up:** commit in two steps (cleanup, then the alert reader), staging files by name. Note the answers to Q-4 to Q-7 and the knock-on questions Q-9 and Q-11 to Q-14 for the next phase specs. Add 2 or 3 lines on what I learned to the `read_alerts.py` docstring. | NFR-5 | T-3.3 | S (0.25 h) | Two commits; `git show --stat` lists only project code files; the open questions have a recorded answer or an owner and a "decide before Phase N" date. |

Totals: 3 stages, 11 tasks.

## 7. Testing strategy

**Unit tests (offline, sockets blocked):** `tests/test_jobs.py` (the 14 existing tests plus host checks) and `tests/test_alerts.py` (synthetic emails, T-2.4). Blocking `socket.socket` in an autouse fixture turns NFR-1 into a test that fails on any network attempt, now and in later refactors.

**Manual end-to-end on real emails** (in the local folder only):

| # | Test | Expected result |
|---|---|---|
| E1 | `read_alerts.py` on the inbox folder after several days of alerts | 20 or more different jobs printed; summary counts add up. |
| E2 | For 3 emails, compare each with the printed list (the mail client shows the email; the `source` field shows which jobs came from it) | Every job in the email appears exactly once, and no non-job link appears. **Pass condition, with E1 and E3.** |
| E3 | Run E1 again with Wi-Fi turned off | Same output: proves no network is needed or attempted. |
| E4 | Copy one email so it is in the folder twice; run | Job count unchanged (duplicates removed across emails). |
| E5 | Put a non-alert `.eml` and a truncated file in the folder | Both skipped with a one-line warning each; exit code 0 if the rest parse. |

**Guardrails:**

| # | Check | Expected result |
|---|---|---|
| G1 | `git status` from the project folder | Only code, tests and the synthetic fixture are listed. |
| G2 | Search the project folder for `*.eml` and `*.msg` | Only `tests/fixtures/synthetic_alert.eml`. |
| G3 | Printed output | No query strings, no tracking or token URLs. |
| G4 | `grep` `alerts.py`, `jobs.py` and `read_alerts.py` for `playwright`, `urllib.request`, `requests`, `http.client`, `webbrowser` | No matches. |

**How each NFR is verified:** NFR-1 by the socket-blocking tests, E3 and G4; NFR-2 by the T-2.4 cases and E5; NFR-3 by G1 to G3; NFR-4 by `read_alert_folder()` returning `list[Job]`; NFR-6 by the exit-code-2 test.

## 8. Rollout & rollback

- No flags. `read_alerts.py` is a new, separate script; Phase 1 is restored to its committed state.
- **Order:** T-2.1 cleanup commit first (it can be reverted alone), then the alert reader.
- **Rollback:** `git revert` either commit.
- **Monitoring:** the summary line and exit code 2 on a 0-job alert. Logging and notifications are Phase 7.
- **Data retention:** delete old `.eml` files from the inbox folder by hand once Phase 3 stores the jobs. A retention rule belongs in the Phase 3 plan.

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Alerts are missing, weekly, capped at a few jobs, or don't match my searches well, so Phase 2 can't reach 20 jobs or misses fitting roles | M | H | T-1.1 and T-1.3 come first and find out within days; the decision table says when to stop and re-plan; keep the weekly hand spot-check (Q-10). |
| Links are tracking redirects with no visible job ID: weaker duplicate removal and a changed Phase 3 key | M | M | Q-6 fallback key; Q-5 asks about offline decoding; Q-11 flags it for Phase 3. |
| Links carry auto-login tokens that leak through printing, commits, OneDrive or test fixtures | M | H | Never print or store query strings; inbox folder outside OneDrive and git; `*.eml` in `.gitignore`; synthetic fixtures only; G1 to G3. |
| A spoofed or malicious email (untrusted input): parser abuse, terminal escape sequences, links to look-alike hosts | L | M | Standard-library parsing without rendering; size cap; sender check; host allowlist; control characters stripped. |
| Saving `.eml` by hand is tedious and I stop doing it; or the client only saves `.msg` | M | M | Save in batches a few times a week; Q-3 for `.msg`; mailbox access as a separate later decision (C-2, Q-14). |
| Someone (me, or an agent) runs the old scraping code or `open_portal.py` against the site | L | M | Scraping code removed from `main`; Q-9 decides Phase 1's future; nothing in Phase 2 imports Playwright (G4). |
| Alert email format changes over time | M | L | Exit code 2 on 0 jobs from an alert; constants in one place with dated comments. |
| My reading of the terms is wrong (emails are fine, but downstream use is not) | L | M | Q-8, Q-12, Q-13 flag every downstream use (storing, scoring via an API, applying) for my decision before that phase. |
| Committing from the home-folder git repo picks up unrelated or private files | M | M | Stage by name, never `git add -A`; consider a separate repo for `Job_Agent`. |

## 10. Timeline & critical path

| Stage | Tasks | Work | Calendar |
|---|---|---|---|
| 1 — Get a real sample | T-1.1 to T-1.3 | about 1.5 h | 1 to 3 days waiting for the first alert |
| 2 — Clean up and build the parser | T-2.1 to T-2.4 | about 3.5 to 5.5 h | 1 or 2 evenings (T-2.1 can run during the Stage 1 wait) |
| 3 — Script, guardrails, Done-when | T-3.1 to T-3.4 | about 1.75 h | 3 to 10 days waiting for 20+ jobs, overlapping Stage 2 |

Total work is about 6 to 9 hours. Total calendar time is roughly 1 to 2 weeks, set by alert delivery, not by coding.

**Critical path:** T-1.1 → (wait for the first alert) → T-1.2 → T-1.3 → T-2.2 → T-2.4 → T-3.2 → T-3.3 (wait until 20+ jobs) → T-3.4.
T-2.1 runs in parallel during the first wait. T-2.3 runs alongside T-2.2. T-3.1 runs alongside T-2.4.

**Milestones:** first alert saved and studied (end of Stage 1, with a go/no-go on the decision table); parser passes offline tests on synthetic and real emails (end of Stage 2); Done-when passes (end of Stage 3).

## 11. Traceability

| Requirement | Tasks |
|---|---|
| FR-1 Turn on alerts | T-1.1 |
| FR-2 Save `.eml` to the local folder | T-1.2 |
| FR-3 Read every saved email | T-2.2, T-3.1 |
| FR-4 Title | T-1.3, T-2.2 |
| FR-5 Link | T-1.3, T-2.2 |
| FR-6 Job ID if present | T-1.3, T-2.2, T-2.3 |
| FR-7 Duplicates removed across emails | T-2.2, T-2.3 |
| FR-8 Print the list | T-3.1 |
| FR-9 Done when | T-3.3 |
| NFR-1 No network requests | T-2.1, T-2.2, T-2.4 |
| NFR-2 Untrusted input | T-1.3, T-2.2, T-2.4 |
| NFR-3 Data stays local, no real samples committed | T-1.2, T-2.4, T-3.2 |
| NFR-4 Reusable output and constants | T-2.1, T-2.3 |
| NFR-5 Learning outcome | T-1.3, T-3.1, T-3.4 |
| NFR-6 Fail loudly on format change | T-2.2, T-2.4, T-3.1 |
| C-1 to C-6 | Respected by design; C-2 and C-6 are carried as Q-9 and Q-11 to Q-14 |

Every requirement maps to at least one task. Every task maps to a requirement; T-2.4 is testing, T-3.4 is wrap-up. No task depends on a task in a later stage.

Not covered on purpose: automatic mailbox access, offline decoding of tracking links, and every Ideation-phase knock-on. These wait for decisions (C-2, Q-5, Q-9, Q-11 to Q-14).
