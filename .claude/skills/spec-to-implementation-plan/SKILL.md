---
name: spec-to-implementation-plan
description: Turn a spec document (PRD, technical spec, RFC, design doc, requirements file, user stories) into a detailed, phased implementation plan with tasks, dependencies, acceptance criteria, risks and a requirements-to-tasks traceability check. Use this whenever the user shares or points to a spec file and asks for an implementation plan, build plan, execution plan, engineering breakdown, task breakdown, roadmap, work plan, or "how do we build this" — even if they don't say "implementation plan" explicitly.
metadata:
  preferred-model: opus
---

# Spec → Implementation Plan

You turn a specification document into an implementation plan an engineering team could pick up and start executing on Monday morning. The plan is the bridge between "what we want" (the spec) and "what we'll do, in what order, and how we'll know it's done".

## Model: use Opus

This skill is meant to run on Opus, because good planning needs careful reading, reasoning about dependencies and spotting gaps in the spec. A skill can't force the model, so enforce it here:

- If you are already running on Opus, do the work yourself.
- If you are on a different model and can spawn subagents (the Agent tool), delegate the planning (steps 1–7 below) to a subagent with `model: "opus"`. Give it the spec's path, any codebase path, the team context the user gave, and the path of `references/plan-template.md`, and ask it to write the plan file and return a short summary. Then relay that summary to the user.
- If you are on a different model and can't spawn subagents, do the work yourself and tell the user in one line that it was not run on Opus.

## Inputs

- **The spec** — usually a file (.md, .txt, .docx, .pdf, Google Doc, Notion page) or pasted text. Read the *whole* thing before planning. Specs bury important constraints in appendices, footnotes and "out of scope" sections, and a plan built from a skim misses them.
- **A codebase** (optional) — if one is available in the working directory or the user mentions one, look at it before designing. A plan that names the real modules, files and patterns is far more useful than a generic one. Skim the structure, the main entry points, and anything the spec touches; don't try to read everything.
- **Team context** (optional) — team size, deadline, tech stack, methodology. Use whatever the user gave. If it's missing, don't stop to ask — make a reasonable assumption and state it in the plan's Assumptions section.

Only ask the user a question before starting if the spec is missing, unreadable, or so contradictory that any plan would be guesswork. Otherwise, plan first and list open questions in the plan itself — a concrete draft with flagged questions is more useful than a round of back-and-forth.

## Process

### 1. Extract the requirements

Go through the spec and pull out every requirement into a numbered list with stable IDs:

- `FR-1, FR-2…` functional requirements (what the system does)
- `NFR-1…` non-functional requirements (performance, security, scale, accessibility, compliance, observability)
- `C-1…` constraints (tech stack, deadlines, budget, dependencies on other teams, things explicitly out of scope)

If the spec already numbers its requirements, keep its numbering so people can cross-reference. Quote or tightly paraphrase — don't reinterpret yet.

### 2. Find the gaps

Specs are almost never complete. Look for:

- **Ambiguities** — terms that could mean two things ("real-time", "fast", "users")
- **Missing pieces** — error handling, empty states, permissions, migrations of existing data, rollback, analytics, admin tooling, edge cases
- **Contradictions** — two sections that can't both be true
- **Unstated dependencies** — other teams, third-party APIs, legal/security review

For each, write an open question *and* the assumption you'll plan around until it's answered. This keeps the plan usable while making the risk visible.

### 3. Design the approach

Before breaking into tasks, decide the shape of the solution at a high level:

- Components/services involved and how they interact
- Data model changes (new tables/fields, migrations)
- API or interface contracts
- Key technical decisions and the alternatives you rejected (one line each on why)

Keep this proportional — a small feature needs a paragraph, a new platform needs a page. If there's a codebase, ground the design in its existing patterns.

### 4. Break it into phases and tasks

Group the work into phases that each deliver something testable or demonstrable (e.g. "Phase 1: data model + read API", "Phase 2: UI behind a feature flag"). Early phases should de-risk the hardest or most uncertain parts — if a third-party integration might not work, find out in week one, not week six.

Each task gets:

| Field | What goes in it |
|---|---|
| ID | `T-1.1` (phase.task) |
| Title | Short, starts with a verb |
| Description | What to build, concretely. Name files/modules if you know them |
| Covers | Requirement IDs it satisfies (`FR-2, NFR-1`) |
| Depends on | Task IDs that must finish first |
| Estimate | S / M / L (S ≈ ≤1 day, M ≈ 2–3 days, L ≈ 4–5 days). Split anything bigger than L |
| Acceptance criteria | How a reviewer knows it's done — observable and testable |

Size tasks so one engineer can finish one in a week or less. Bigger tasks hide risk.

### 5. Cover what teams usually forget

Make sure the plan includes tasks (not just mentions) for:

- Testing — unit, integration, end-to-end, and how NFRs (e.g. latency) will be measured
- Data migration/backfill, if existing data is affected
- Feature flags, rollout and rollback
- Monitoring, logging, alerting, analytics events
- Documentation and any support/ops handover
- Security/privacy review where the spec touches user data, auth or payments

### 6. Risks, timeline, open questions

- **Risks** — each with likelihood (L/M/H), impact (L/M/H) and a mitigation
- **Timeline** — rough phase durations and the critical path (the chain of dependent tasks that sets the minimum duration). State team-size assumptions.
- **Open questions** — from step 2, with an owner if the spec names stakeholders

### 7. Check your work

Before finishing, build the traceability check: every requirement ID maps to at least one task, and every task maps to at least one requirement (or is clearly supporting work such as testing or rollout). Fix any gaps you find — an unmapped requirement is the single most common way a plan fails. Also check that no task depends on a task in a later phase.

## Output

Follow the structure in `references/plan-template.md` — read it before writing. Save the plan as a Markdown file named after the spec, e.g. `checkout-redesign-implementation-plan.md`, next to the spec or in the output location the user or environment specifies. If the user asked for a different format (Word, Google Doc, Jira-ready CSV), produce that instead with the same content.

In your chat reply, don't paste the whole plan. Give a short summary: number of phases and tasks, the critical path / rough duration, the top 2–3 risks, and the open questions that most need an answer before work starts.

## Tone

Write for engineers and an engineering manager: direct, specific, no filler. Prefer "Add `status` column to `orders` table with migration" over "Update the database to support statuses". Where you're guessing, say so — false confidence in a plan is worse than a flagged assumption.