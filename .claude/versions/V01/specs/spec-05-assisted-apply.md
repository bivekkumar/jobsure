# Spec 5: Assisted apply

## Goal
Go from a shortlist to an application in about 1 minute per job, with me approving every application.

## Scope
**In scope**
- Reviewing the shortlist, opening a job link, and recording the result in the tracker
- The daily application limit

**Out of scope (handled in other specs)**
- hirist (Spec 6)
- Scheduled runs (Spec 7; applying stays manual)

**Not in version 1:** applying with no human confirmation, a custom CV for each job, answering recruiter chats or messages.

## Requirements
- Show each shortlisted job's score and reason.
- When I choose a job, open its link in my normal browser. The script does nothing else on the portal.
- I apply by hand, then record "y/n/later" in the tool, which saves the status and date. On both portals, clicking Apply sends my profile immediately.
- Stop at the daily limit of about 15 applications.

**Learn:** putting a human check inside a script, and recording results reliably.

**Targets** (checked after 4 weeks of daily use)
- 10 to 20 applications a week, all scored 7 or higher (tracker export).
- Response rate higher than my manual baseline (recruiter actions or calls per 10 applications, from the tracker).

## Deliverables
An apply step that works through the shortlist and keeps the tracker up to date.

## Dependencies
- Spec 3 (tracker)
- Spec 4 (scores and reasons)

## Acceptance criteria
- I apply to 5 real jobs this way, and the tracker shows all 5 correctly.
- Choosing a job opens it in my normal browser; the script never fetches the page or clicks on it.
- The run stops when the daily limit is reached.

## Open questions
- How does the tracker record recruiter actions or calls, needed for the response-rate metric? Tracking them is listed only as a post-version-1 idea.
