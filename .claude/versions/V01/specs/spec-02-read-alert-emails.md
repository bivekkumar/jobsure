# Spec 2: Read job alert emails

## Goal
Turn iimjobs job alert emails into one list of jobs, without the script ever contacting the iimjobs website. This is the input for the tracker and scoring.

## Scope
**In scope**
- iimjobs alert emails saved by hand as `.eml` files
- A deduplicated, printed list of jobs

**Out of scope (handled in other specs)**
- Storing jobs across runs (Spec 3)
- Scoring (Spec 4)
- Opening job links (Spec 5)
- hirist (Spec 6)
- Scheduling and mailbox access (Spec 7)

## Requirements
- The script never acts on the portals: no fetching pages, no clicking, and no Playwright, on iimjobs or hirist.
- Turn on iimjobs job alerts for my searches.
- Save each alert email from my inbox by hand as a `.eml` file into a local folder outside OneDrive and git (`%LOCALAPPDATA%\JobBot\inbox\iimjobs`). Saving by hand is replaced by mailbox access in Spec 7.
- A script reads every saved email, picks out each job's title and link, pulls out the job ID if the email has one, removes duplicates across emails, and prints the list.
- This reading step never opens, follows or resolves any link.
- The email format is not known yet, so the first step is to set up alerts and study one real email.
- If a run finds 0 jobs, alert me. Match on link patterns rather than fragile layout.
- Job links on iimjobs and hirist follow the pattern `/j/<title>-<job id>`.

**Learn:** how an email file is built (headers, MIME parts, HTML and plain text), reading HTML with Python's standard library, and treating outside content as untrusted input.

## Deliverables
A script that prints one deduplicated list of jobs from the saved emails.

## Dependencies
- Spec 0
- iimjobs job alerts turned on and arriving

## Acceptance criteria
- From alert emails saved over a few days, the script prints 20 or more different jobs.
- For 3 of those emails, every job I see in the email appears exactly once in the printed list and nothing else does.
- The run makes no network requests.
- A run that finds 0 jobs says so clearly.

## Open questions
- Which exact searches to save as alerts: titles, experience band, locations, posted within 1 or 3 days?
- Can alerts meet the goal of never missing a fitting role posted in the last 24 hours? They may be delayed or filtered differently from search.
