# Spec 6: Add hirist

## Goal
The same flow on the second portal, after it is proven on iimjobs.

## Scope
**In scope**
- Moving site-specific values into the config file
- Adding hirist as a second entry

**Out of scope (handled in other specs)**
- Scheduling and mailbox access (Spec 7)
- Other portals (not in version 1)

## Requirements
- Read the hirist terms of use before starting this phase.
- Move the site-specific values (such as alert sender address, link pattern, and inbox folder) into the config file, then add hirist as a second entry.
- Both portals run on the same platform, so one approach works for both.

**Learn:** separating settings from code, which makes adding a portal a config change.

## Deliverables
A config file with iimjobs and hirist entries, and one run covering both.

## Dependencies
- Specs 2 to 5
- A hirist account with job alerts turned on

## Acceptance criteria
- One run collects, scores and lists jobs from both portals.
- The site-specific values are in the config file, not in code.

## Open questions
- Do hirist's terms allow the same approach, and what do its alert emails look like?
- Which exact searches to save as hirist alerts?
