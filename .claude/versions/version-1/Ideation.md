# JobBot — Ideation & Step-by-Step Build Plan

Dec 9, 2026 · @Bivek

## Problem and goal

JobBot is a personal tool that finds fresh senior AI product roles on iimjobs and hirist every day, ranks them against my profile, and helps me apply in minutes instead of hours.

**The problem today**

- New roles go up daily, and the first few days matter most. Checking two portals by hand is easy to skip.
- Most listings don't fit: too junior, not AI, wrong location. Sorting through them takes most of the time.
- I have no single record of what I applied to, when, and what happened next.

**The goal**

- Spend 15 minutes a day on the search instead of about 1 hour.
- Apply only to roles that fit: Head of Product, Director, or Group PM in AI, leading 5 to 10 people.
- Never miss a fitting role posted in the last 24 hours.
- Build it in small steps, where each step works on its own and teaches me something.

## User and design principles

The only user is me, running JobBot on my own laptop with my own logged-in accounts. Five principles guide every build decision:

1. **I approve every application.** On both portals, clicking Apply sends my profile immediately. So JobBot finds, ranks, and opens jobs, but I confirm each apply.
2. **Fit beats volume.** At director level, 10 well-matched applications a week beat 100 random ones.
3. **Browse like a person.** Pause a few seconds between pages, cap applications at about 15 a day, and never run in parallel. This protects my accounts.
4. **Each step works on its own.** Every phase ends with something I can use, even if I stop there.
5. **Store data locally.** My login session, CV, and tracker stay on my laptop.

## Scope for version 1

Version 1 covers iimjobs and hirist only. Both run on the same platform: every job link follows the pattern `/j/<title>-<job id>`, so one approach works for both. I build and test on iimjobs first, then add hirist.

| In version 1 | Not in version 1 |
| --- | --- |
| Reading my saved search pages on iimjobs and hirist | LinkedIn, Naukri, Bayt, GulfTalent, company career sites |
| Saving jobs to a local tracker without duplicates | Applying with no human confirmation |
| Scoring fit by keywords, then with AI | Writing a custom CV for each job |
| Assisted apply: open the job, I confirm, the tool clicks Apply | Answering recruiter chats or messages |
| A daily scheduled run and a summary of new matches | A web dashboard or mobile app |

## Step-by-step build plan

The build runs in 8 phases, about 1 evening each, so about 2 to 3 weeks at an evening or two a week. Each phase ends with a working result and a clear test. I don't start the next phase until that test passes.

### Phase 0 — Watch myself do it by hand

- **Goal:** Understand the real flow before automating it.
- **Do:** Apply to 3 jobs on iimjobs and 2 on hirist by hand. Note every click, what Apply does (one click or a form), any screening questions, and how long each takes. Install Python, VS Code, and Playwright.
- **Learn:** How the portals behave, and the basics of a Python setup.
- **Done when:** I have one page of notes on the apply flow, and `playwright --version` runs.

### Phase 1 — Open the portal already logged in

- **Goal:** A script that opens Chrome with my iimjobs session saved.
- **Build:** A persistent browser profile. The first time, I log in by hand; after that, the script reuses the session.
- **Learn:** Browser contexts, and why saving the session beats storing a password.
- **Done when:** I close and rerun the script, and I'm still logged in.

### Phase 2 — Read one search page

- **Goal:** Turn a search results page into a list of jobs.
- **Build:** Open my saved search URL, scroll to load more, collect every link containing `/j/`, and pull out the title and job ID.
- **Learn:** Selectors, waiting for pages to load, and inspecting a page with Chrome DevTools.
- **Done when:** The script prints 20 or more jobs that match what I see on screen.

### Phase 3 — Remember what I've seen

- **Goal:** A tracker that shows only new jobs.
- **Build:** A SQLite table with job ID, portal, title, URL, status, and date found. Add a CSV export so I can open it in a spreadsheet.
- **Learn:** Basic SQL, and deduplicating by job ID.
- **Done when:** Running twice in a row shows 0 new jobs the second time.

### Phase 4 — Score the fit

- **Goal:** Rank jobs so the best 5 to 10 rise to the top.
- **Build:** Open each new job and read its description. Version A: keyword rules (boost words such as AI, Head of Product, team; reject words such as associate or 1-3 years). Version B: send the description and my profile to the Claude API, which returns a score from 1 to 10 and a one-line reason.
- **Learn:** Prompt design for scoring, and comparing a simple rule with an AI model.
- **Done when:** Over 30 jobs, the top 10 by score match my own top 10 at least 7 times.

### Phase 5 — Assisted apply

- **Goal:** Go from a shortlist to an application in about 1 minute per job.
- **Build:** Open each shortlisted job, show its score and reason, and ask "Apply? y/n/later". On yes, click Apply, pause so I can answer any screening questions, then mark the job as applied with the date. Stop at the daily limit.
- **Learn:** Clicking and filling forms reliably, and putting a human check inside a script.
- **Done when:** I apply to 5 real jobs this way, and the tracker shows all 5 correctly.

### Phase 6 — Add hirist

- **Goal:** The same flow on the second portal.
- **Build:** Move the site-specific values (home URL, search URLs, link pattern, Apply button text) into a config file, then add hirist as a second entry.
- **Learn:** Separating settings from code, which makes adding a portal a config change.
- **Done when:** One run collects, scores, and lists jobs from both portals.

### Phase 7 — Run it every morning

- **Goal:** Have the shortlist ready before I sit down.
- **Build:** Schedule the collect and score steps for 8:30 am with cron or Windows Task Scheduler, then send a summary of new matches (a file, an email, or a Telegram message). Apply stays manual.
- **Learn:** Scheduling, logging, and handling failures when a page changes.
- **Done when:** 5 mornings in a row, a summary arrives without my doing anything.

## Tech stack and architecture

&#91;embedded content: JobBot flow · 4 automatic steps, 4 with me\]

The top row runs unattended each morning. The bottom row runs only while I'm at the laptop, and nothing is sent without my yes.

| Part | Choice | Why |
| --- | --- | --- |
| Language | Python 3.11 or newer | Easy to read, with the largest set of tutorials |
| Browser control | Playwright | Waits for pages to load by itself and keeps my login session |
| Tracker | SQLite, with CSV export | One file, no server, opens in Excel |
| Settings | One YAML config file | Change searches and keywords without editing code |
| Scoring | Keyword rules first, then the Claude API | Start free and simple, then upgrade |
| Scheduler | cron (Mac) or Task Scheduler (Windows) | Built into the operating system |
| Daily summary | Email or Telegram bot | Shortlist arrives on my phone |

## Risks and guardrails

The biggest risk is losing access to my accounts. Every other risk can be fixed in an evening.

| Risk | What happens | Guardrail |
| --- | --- | --- |
| Portal flags automated use | Account restricted mid-search | Human-paced delays, about 15 applies a day, one browser at a time, no headless mode |
| One-click Apply sends by mistake | An application goes to a poor-fit role | The tool clicks Apply only after I type "y" for that job |
| Page layout changes | The script finds 0 jobs or can't find Apply | Match on link patterns and button text rather than fragile selectors; alert me when a run finds 0 jobs |
| AI scores misjudge fit | Good roles are buried or bad ones pushed up | Store the reason with each score; check scores against my own picks every few weeks |
| Stale profile or CV on the portal | One-click apply sends an old CV | Update both portal profiles in Phase 0, and again whenever my CV changes |
| Login session leaks | Someone else uses my accounts | Keep the browser profile folder on my laptop only; never upload or share it |

I should also read the iimjobs and hirist terms of use before Phase 5. Many job portals restrict automated access, and the human-confirmed design is meant to stay on the safe side of that.

## Success metrics

JobBot succeeds if it saves time and produces interviews, not if it sends many applications. I'll check these targets after 4 weeks of daily use.

| Metric | Target | How I measure it |
| --- | --- | --- |
| Daily time spent on job search | 15 minutes or less | My own timer, for one week before and one week after |
| Fitting roles missed | 0 posted in the last 24 hours | Spot-check both portals by hand once a week |
| Score accuracy | 7 of my top 10 picks in the tool's top 10 | Phase 4 test, repeated monthly |
| Applications sent | 10 to 20 a week, all scored 7 or higher | Tracker export |
| Response rate | Higher than my manual baseline | Recruiter actions or calls per 10 applications, from the tracker |
| Script reliability | 5 of 5 morning runs succeed | Run log |

## Open questions and idea backlog

**Decide before Phase 2**

- [ ] Which exact searches to save on each portal: titles, experience band, locations, posted within 1 or 3 days?
- [ ] Will I run this on Windows or Mac? That decides the scheduler in Phase 7.
- [ ] Do I want an Anthropic API key for Phase 4B, or stay with keyword scoring for now?
- [ ] Where should the daily summary go: a file, email, or Telegram?

**Ideas for after version 1**

- Add Gulf portals (Bayt, GulfTalent) and company career sites such as Ooredoo for Qatar and UAE roles.
- Have AI draft answers to screening questions for me to edit.
- Choose the best of 2 or 3 CV versions for each job (AI-focused, leadership-focused, telecom).
- Write a short note to the recruiter for jobs that score 9 or 10.
- Track recruiter actions and follow up on applications with no response after 10 days.
- A weekly report: which titles and companies respond most.
