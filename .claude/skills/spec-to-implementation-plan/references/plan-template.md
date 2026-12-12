# Implementation plan template

Use these sections in this order. Scale each to the size of the spec — a small feature may have one phase and a two-line approach; drop a section only if it truly doesn't apply, and say "None" rather than silently omitting Risks or Open questions.

````markdown
# Implementation Plan: <Feature / Project name>

**Source spec:** <file name or link, version/date if known>
**Plan date:** <date>
**Assumed team:** <e.g. 2 backend, 1 frontend, 1 QA — stated or assumed>

## 1. Summary
2–4 sentences: what is being built, the overall approach, number of phases, rough duration.

## 2. Requirements
### Functional
- FR-1: ...
### Non-functional
- NFR-1: ...
### Constraints & out of scope
- C-1: ...

## 3. Assumptions & open questions
| # | Question / gap | Assumption used in this plan | Owner |
|---|---|---|---|
| Q-1 | ... | ... | ... |

## 4. Technical approach
- Architecture / components
- Data model changes
- APIs / interfaces
- Key decisions (and rejected alternatives, one line each)

## 5. Workflow diagram
How the finished system runs, end to end, from trigger to final output.

```mermaid
flowchart TD
    start([Trigger: user action, schedule or event]) --> input[/Input and its source/]
    input --> valid{Input valid?}
    valid -- no --> reject[Report the error and stop]
    valid -- yes --> step1["Processing step<br/>module.function · T-1.1"]
    step1 --> call["External system call<br/>T-1.2"]
    call -- failure or timeout --> recover[Retry, fall back or alert]
    call -- success --> store[(Data store)]
    store --> output([Output the user sees])
```

| Step | What happens | Input → output | On failure | Tasks |
|---|---|---|---|---|
| 1 | ... | ... | ... | T-1.1 |

## 6. Phases & tasks
### Phase 1 — <name> (goal: <what is demonstrable at the end>)
| ID | Task | Covers | Depends on | Est. | Acceptance criteria |
|---|---|---|---|---|---|
| T-1.1 | ... | FR-1 | — | M | ... |

### Phase 2 — ...

## 7. Testing strategy
Unit / integration / E2E / performance — what, where, and how NFRs are verified.

## 8. Rollout & rollback
Feature flags, staged rollout, migration order, rollback steps, monitoring and alerts.

## 9. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|

## 10. Timeline & critical path
Phase durations, the critical path (T-x → T-y → ...), milestones.

## 11. Traceability
| Requirement | Tasks |
|---|---|
| FR-1 | T-1.1, T-2.3 |
Note any requirement with no task, and why (e.g. deferred pending Q-2).
````

## Workflow diagram rules

Section 5 is required in every plan, whatever its size.

- Use a Mermaid `flowchart` in a fenced block, so it renders in Markdown viewers and stays editable as text. The example above shows the shape; replace every node with the real ones.
- Draw the whole runtime flow: triggers, inputs, processing steps, decision points, external systems, data stores and outputs.
- Include the failure, empty and retry paths, not only the happy path.
- Mark manual steps (done by a person) so they are distinct from automated ones.
- Label nodes with the module or function where known, and the task ID that builds it. IDs must match Section 6.
- Past about 20 nodes, split into one overview diagram and one diagram per stage of the flow.
- Quote any label containing brackets, parentheses or other punctuation: `A["load_eml(path)"]`.
- Give every node a row in the table below the diagram, or group closely linked nodes in one row.
