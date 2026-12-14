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

1. **I approve every application.** On both portals, clicking Apply sends my profile immediately. So JobBot finds and ranks jobs and opens job links in my normal browser, but I apply by hand and record the result.
2. **Fit beats volume.** At director level, 10 well-matched applications a week beat 100 random ones.
3. **The script never acts on the portals.** No fetching pages, no clicking, and no Playwright, on iimjobs or hirist. It may only open a job link in my normal browser. I cap applications at about 15 a day.
4. **Each step works on its own.** Every phase ends with something I can use, even if I stop there.
5. **Store data locally.** My CV, tracker, and mailbox token stay on my laptop. The one exception is AI scoring, which sends the job text and a short profile with no contact details to the Claude API.

## Scope for version 1

Version 1 covers iimjobs and hirist only. Both run on the same platform: every job link follows the pattern `/j/<title>-<job id>`, so one approach works for both. I build and test on iimjobs first, then add hirist.

| In version 1 | Not in version 1 |
| --- | --- |
| Reading job alert emails from iimjobs, then hirist | LinkedIn, Naukri, Bayt, GulfTalent, company career sites |
| Saving jobs to a local tracker without duplicates | Applying with no human confirmation |
| Scoring fit by keywords, then with AI | Writing a custom CV for each job |
| Assisted apply: the tool opens the job link, I apply by hand, it records the result | Answering recruiter chats or messages |
| A daily scheduled run and a summary of new matches | A web dashboard or mobile app |

## Step-by-step build plan

The build runs in 8 phases, about 1 evening each, so about 2 to 3 weeks at an evening or two a week. Each phase ends with a working result and a clear test. I don't start the next phase until that test passes.

### Phase 0 — Watch myself do it by hand

- **Goal:** Understand the real flow before automating it.
- **Do:** Apply to 3 jobs on iimjobs and 2 on hirist by hand. Note every click, what Apply does (one click or a form), any screening questions, and how long each takes. Install Python and VS Code.
- **Learn:** How the portals behave, and the basics of a Python setup.
- **Done when:** I have one page of notes on the apply flow, and `python --version` runs.

### Phase 1 — Open the portal already logged in (retired)

Retired on Dec 14, 2026: the script no longer uses Playwright or a logged-in session on either portal. This phase was built before that decision. TBD: whether to delete its code and saved browser profile.

### Phase 2 — Read job alert emails

- **Goal:** Turn iimjobs job alert emails into one list of jobs, without the script ever contacting the iimjobs website.
- **Build:** Turn on iimjobs job alerts for my searches. Save each alert email from my inbox by hand as a `.eml` file into a local folder outside OneDrive and git (`%LOCALAPPDATA%\JobBot\inbox\iimjobs`). A script reads every saved email, picks out each job's title and link, pulls out the job ID if the email has one, removes duplicates across emails, and prints the list. This reading step never opens, follows or resolves any link. The email format is not known yet, so the first step is to set up alerts and study one real email. Saving by hand is replaced by read-only mailbox access in Phase 7.
- **Learn:** How an email file is built (headers, MIME parts, HTML and plain text), reading HTML with Python's standard library, and treating outside content as untrusted input.
- **Done when:** From alert emails saved over a few days, the script prints 20 or more different jobs; for 3 of those emails, every job I see in the email appears exactly once in the printed list and nothing else does; and the run makes no network requests.

### Phase 3 — Remember what I've seen

- **Goal:** A tracker that shows only new jobs.
- **Build:** A SQLite table with job ID, portal, title, URL, status, and date found. Add a CSV export so I can open it in a spreadsheet.
- **Learn:** Basic SQL, and deduplicating by job ID.
- **Done when:** Running twice in a row shows 0 new jobs the second time.

### Phase 4 — Score the fit

- **Goal:** Rank jobs so the best 5 to 10 rise to the top.
- **Build:** Score in two stages. Stage 1 scores every new job on the fields in the alert email, using keyword rules (boost words such as AI, Head of Product, team; reject words such as associate or 1-3 years). Stage 2: for the top 5 to 10 only, I save the job descriptions by hand, and the Claude API scores each description against a short profile with no contact details, returning a score from 1 to 10 and a one-line reason.
- **Learn:** Prompt design for scoring, and comparing a simple rule with an AI model.
- **Done when:** Over 30 jobs, the top 10 by score match my own top 10 at least 7 times.

### Phase 5 — Assisted apply

- **Goal:** Go from a shortlist to an application in about 1 minute per job.
- **Build:** Show each shortlisted job's score and reason. When I choose it, open its link in my normal browser. I apply by hand, then record "y/n/later" in the tool, which saves the status and date. Stop at the daily limit.
- **Learn:** Putting a human check inside a script, and recording results reliably.
- **Done when:** I apply to 5 real jobs this way, and the tracker shows all 5 correctly.

### Phase 6 — Add hirist

- **Goal:** The same flow on the second portal.
- **Build:** Move the site-specific values (such as alert sender address, link pattern, and inbox folder) into a config file, then add hirist as a second entry.
- **Learn:** Separating settings from code, which makes adding a portal a config change.
- **Done when:** One run collects, scores, and lists jobs from both portals.

### Phase 7 — Run it every morning

- **Goal:** Have the shortlist ready before I sit down.
- **Build:** Add read-only mailbox access that fetches only the job alert emails. Schedule intake and stage 1 scoring for 8:30 am with cron or Windows Task Scheduler, then send a summary of new matches (a file, an email, or a Telegram message). Saving descriptions, stage 2, and applying stay manual.
- **Learn:** Scheduling, logging, and handling failures when the mailbox or email format changes.
- **Done when:** 5 mornings in a row, a summary arrives without my doing anything.

## Tech stack and architecture

&#91;embedded content: JobBot flow · 4 automatic steps, 4 with me\]

The top row runs unattended each morning. The bottom row runs only while I'm at the laptop, and I apply by hand.

| Part | Choice | Why |
| --- | --- | --- |
| Language | Python 3.11 or newer | Easy to read, with the largest set of tutorials |
| Mailbox access | Read-only, alert emails only | A summary can be ready before I sit down |
| Tracker | SQLite, with CSV export | One file, no server, opens in Excel |
| Settings | One YAML config file | Change searches and keywords without editing code |
| Scoring | Keyword rules on email fields, then the Claude API on saved descriptions | Start free and simple, and use AI only on the top jobs |
| Scheduler | cron (Mac) or Task Scheduler (Windows) | Built into the operating system |
| Daily summary | Email or Telegram bot | Shortlist arrives on my phone |

## Risks and guardrails

The biggest risk is losing access to my accounts. Every other risk can be fixed in an evening.

| Risk | What happens | Guardrail |
| --- | --- | --- |
| Portal flags automated use | Account restricted mid-search | The script never fetches or clicks on a portal; I apply by hand |
| Alert email format changes | The script finds 0 jobs | Match on link patterns rather than fragile layout; alert me when a run finds 0 jobs |
| AI scores misjudge fit | Good roles are buried or bad ones pushed up | Store the reason with each score; check scores against my own picks every few weeks |
| Stale profile or CV on the portal | One-click apply sends an old CV | Update both portal profiles in Phase 0, and again whenever my CV changes |
| Mailbox token leaks | Someone else reads my email | Read-only access; keep the token outside OneDrive and git |

I read the iimjobs terms of use on Dec 10, 2026. I should read the hirist terms before Phase 6.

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
- [ ] Where should the daily summary go: a file, email, or Telegram?

**Raised by the Dec 10 and Dec 14 decisions**

- [ ] Do hirist's terms allow the same approach, and what do its alert emails look like? Check before Phase 6.
- [ ] Should Phase 1's code and saved browser profile be deleted?
- [ ] Which mail provider and protocol does Phase 7 use?
- [ ] Alert links may be tracking redirects or carry login tokens. What does the tracker store so a job can be opened later?
- [ ] The Phase 4 test needs 30 jobs, but stage 2 scores only the top 5 to 10. Which stage must pass it?

## Decisions

- **Dec 10, 2026:** Phase 2 reads iimjobs job alert emails that I save by hand, instead of reading search pages, and the script makes no requests to iimjobs. The iimjobs terms of use exclude robots that crawl or scrape the site.
- **Dec 14, 2026:** The script may open a job link in my normal browser. It does no fetching, clicking, or Playwright on iimjobs or hirist. I apply by hand and record the result. Phase 1 is retired.
- **Dec 14, 2026:** Scoring has two stages: email fields first, then AI scoring of descriptions I save by hand for the top 5 to 10.
- **Dec 14, 2026:** The script gets read-only mailbox access for alert emails, so a summary can be ready before I sit down.
- **Dec 14, 2026:** AI scoring may send job text and a short profile with no contact details to the Claude API.

**Ideas for after version 1**

- Add Gulf portals (Bayt, GulfTalent) and company career sites such as Ooredoo for Qatar and UAE roles.
- Have AI draft answers to screening questions for me to edit.
- Choose the best of 2 or 3 CV versions for each job (AI-focused, leadership-focused, telecom).
- Write a short note to the recruiter for jobs that score 9 or 10.
- Track recruiter actions and follow up on applications with no response after 10 days.
- A weekly report: which titles and companies respond most.
