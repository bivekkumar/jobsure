# Spec 3: Remember what I've seen

## Goal
A tracker that shows only new jobs, giving me one record of jobs and their status.

## Scope
**In scope**
- A SQLite tracker with deduplication
- CSV export

**Out of scope (handled in other specs)**
- Scores and reasons (Spec 4)
- Recording applications (Spec 5)

## Requirements
- A SQLite table with job ID, portal, title, URL, status and date found.
- Deduplicate by job ID.
- Add a CSV export so I can open it in a spreadsheet.
- Keep the tracker and my CV on my laptop (store data locally).

**Learn:** basic SQL, and deduplicating by job ID.

## Deliverables
A SQLite tracker file, and a CSV export that opens in Excel.

## Dependencies
Spec 2 (the job list).

## Acceptance criteria
- Running twice in a row shows 0 new jobs the second time.
- The CSV export opens in a spreadsheet with job ID, portal, title, URL, status and date found.

## Open questions
- Alert emails may not include a job ID. What is the duplicate key then?
- Alert links may be tracking redirects or carry login tokens. What does the tracker store so a job can be opened later?
- Which status values exist? The PRD names a status field, "applied" and "y/n/later", but no full list.
