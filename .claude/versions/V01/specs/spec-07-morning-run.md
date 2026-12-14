# Spec 7: Run it every morning

## Goal
Have the shortlist ready before I sit down. It comes last because it automates steps that must already work.

## Scope
**In scope**
- Read-only mailbox access for alert emails
- A scheduled intake and stage 1 scoring run
- A summary of new matches, and a run log

**Out of scope (handled in other specs)**
- Saving descriptions and stage 2 scoring, which stay manual (Spec 4)
- Applying, which stays manual (Spec 5)

**Not in version 1:** a web dashboard or mobile app.

## Requirements
- Add read-only mailbox access that fetches only the job alert emails.
- Keep the mailbox token outside OneDrive and git.
- Schedule intake and stage 1 scoring for 8:30 am with cron or Windows Task Scheduler.
- Send a summary of new matches: a file, an email, or a Telegram message.
- The unattended steps run each morning. The steps with me run only while I'm at the laptop, and I apply by hand.
- Keep a run log and handle failures, for example when the mailbox or email format changes.

**Learn:** scheduling, logging, and handling failures when the mailbox or email format changes.

**Targets** (checked after 4 weeks of daily use)
- Daily time spent on job search: 15 minutes or less, down from about 1 hour (own timer, one week before and one week after).
- Fitting roles missed: 0 posted in the last 24 hours (spot-check both portals by hand once a week).
- Script reliability: 5 of 5 morning runs succeed (run log).

## Deliverables
Mailbox intake, a scheduled task, a daily summary and a run log.

## Dependencies
- Spec 6 (and therefore Specs 2 to 5)
- A mail provider that allows read-only access
- A chosen summary channel

## Acceptance criteria
- 5 mornings in a row, a summary arrives without my doing anything.
- The mailbox access cannot send, change or delete email.
- The run log records each run's success or failure.
- The scheduled run never applies to a job.

## Open questions
- Which mail provider and protocol?
- Where should the daily summary go: a file, email, or Telegram?
- Will I run this on Windows or Mac? The existing Phase 2 plan assumes a Windows 11 laptop.
