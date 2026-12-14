# Spec 0: Watch myself do it by hand

## Goal
Understand the real flow before automating it. It comes first because every later step depends on how the portals behave.

## Scope
**In scope**
- Applying by hand on both portals, with notes
- Installing the tools
- Updating both portal profiles
- Recording the manual baseline that later metrics compare against

**Out of scope (handled in other specs)**
- Any automation (Specs 2 to 7)

## Requirements
- Apply to 3 jobs on iimjobs and 2 on hirist by hand.
- Note every click, what Apply does (one click or a form), any screening questions, and how long each takes.
- Install Python (3.11 or newer) and VS Code.
- Update both portal profiles so a one-click apply does not send an old CV, and update them again whenever the CV changes.
- Time the daily job search with my own timer for one week (the "before" figure).
- Every phase ends with a working result and a clear test. The next phase does not start until that test passes.

**Background**
- JobBot is a personal tool that finds fresh senior AI product roles on iimjobs and hirist every day, ranks them against my profile, and helps me apply in minutes instead of hours.
- Today: new roles go up daily and the first few days matter most; checking two portals by hand is easy to skip; most listings don't fit (too junior, not AI, wrong location); there is no single record of what I applied to, when, and what happened next.
- The only user is me, on my own laptop with my own logged-in accounts.

## Deliverables
- One page of notes on the apply flow
- A working Python and VS Code setup
- Up-to-date profiles on both portals
- One week of timing figures

## Dependencies
None.

## Acceptance criteria
- One page of notes exists covering the 3 iimjobs and 2 hirist applications.
- `python --version` runs.
- Both portal profiles show the current CV.

## Open questions
- The manual response rate (recruiter actions or calls per 10 applications) is the baseline for a later metric, but no phase says how or over what period to record it.
