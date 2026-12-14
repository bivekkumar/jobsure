---
name: "split-prd-to-specs"
description: "Split a PRD (prd.md) into multiple spec files, one markdown file per spec. Takes the PRD path as its argument. Use for turning a PRD or product idea doc into specs."
---

# Split PRD to specs

Turn one PRD (product requirements document) into a set of specs, with each spec written to its own markdown file. The reason for splitting is that a single PRD mixes vision, scope and details for the whole project. Separate spec files let someone (or Claude in a later session) pick up one spec, build it, and not be overwhelmed by the rest.

## Input

The skill takes one argument: the path to the PRD (for example `/split-prd-to-specs docs/prd.md`).

- If no path was given, ask the user for it. Do not guess or search for a file.
- If the path does not exist or is not readable, say so and ask for the correct path.
- Read the whole document before planning any split.

## Step 1: Identify the specs

Decide the specs from the PRD itself, in this order of preference:

1. **Explicit divisions.** If the PRD already breaks the work into phases, stages, milestones or releases (for example "Phase 1: MVP", "v1 / v2"), make each one a spec, in the same order and with the same names. The output is always called a spec, even when the PRD calls the parts something else.
2. **Implied specs.** If there are none, group the work into specs yourself. Order them by dependency, so that each spec can be built and used once the earlier ones are done. A typical shape is foundation first, then the core feature, then extensions, then polish and scale. Use as many specs as the product needs. Most PRDs fit 3 to 6, and one spec is a sign that you haven't really split.

Show the user the proposed spec list (number, name, one-line goal) before writing any files, and continue straight away unless the user is clearly waiting to approve it. If you derived the specs yourself rather than finding them in the PRD, say so in a sentence, since that is a judgement call the user may want to change.

## Step 2: Write one file per spec

Write the files into a `specs/` folder in the same directory as the PRD (create it if needed). Keep the original PRD untouched.

Name files `spec-01-<short-slug>.md`, `spec-02-<short-slug>.md`, and so on. Use lowercase letters, digits and hyphens in the slug. The zero-padded number keeps the files sorted in build order.

If a file with that name already exists, do not overwrite it. Ask the user whether to overwrite or to write to a different folder.

Use this structure in every spec file, and drop a section only when the PRD truly has nothing for it (don't pad it with filler):

```markdown
# Spec N: <Name>

## Goal
One or two sentences: what this spec achieves and why it comes at this point.

## Scope
**In scope**
- ...

**Out of scope (handled in other specs)**
- ... (name the spec that covers it)

## Requirements
The concrete things this spec must do, taken from the PRD.

## Deliverables
What exists when this spec is finished.

## Dependencies
What must be finished first (earlier specs, external accounts, data, decisions). Write "None" for the first spec.

## Acceptance criteria
Checks someone can run to confirm the spec is done. Make each one observable, for example "a user can log in and see their saved jobs", not "login works well".

## Open questions
Gaps, contradictions or decisions the PRD leaves unsettled for this spec.
```

## Step 3: Stay faithful to the source

The specs should carry the PRD's intent, not a new idea of yours.

- Use the PRD's own wording and terms where possible, so the user recognises their product.
- Put each piece of content in exactly one spec. If something touches two specs, place it where it first becomes necessary and mention it in the other spec's out-of-scope list.
- Do not invent requirements, technologies or numbers that the PRD doesn't state. If a spec needs something the PRD doesn't say (for example how success is measured), record it under **Open questions** instead of making it up. Acceptance criteria may be derived from the stated requirements, but keep them tied to what the PRD says.
- Content that doesn't belong to any spec (general vision, background, risks) should not be lost. Put background in the spec it most affects, and mention in your summary anything you left out and why.

## Step 4: Check and report

Before finishing, verify:

1. Every substantive idea, feature and requirement from the PRD appears in some spec file, or is listed in your summary as intentionally left out.
2. No requirement appears in two specs.
3. The dependencies are consistent: a spec never depends on a later one.
4. Every spec file has all the sections it should.

Then reply briefly with the list of files created (with paths), the spec order in one line each, and the number of open questions in total with the most important one or two named. Don't repeat the contents of the files. If you derived the specs yourself, offer to regroup them differently.