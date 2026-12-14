Review a PRD in two passes: first a tough critique (prd-grill), then update the same PRD with the decisions the user confirms (prd-updater).

1. Get the PRD
The argument is the PRD's file path. If none was given, ask for it and stop.
Read the file. If it doesn't exist or is empty, say so and stop.
2. Grill it (subagent: prd-grill)

Call the Agent tool with subagent_type: "prd-grill". If that agent type isn't available in this session, use general-purpose and include the instructions below in the prompt.

Prompt the grill with the PRD path and full text, and ask it to:

Act as a sceptical senior reviewer (head of product, engineering lead, and the business owner).
Find: unclear problem statement, missing or unmeasurable success metrics, unvalidated assumptions, missing user segments or edge cases, scope creep, unrealistic timelines, missing dependencies, risks (technical, legal, compliance, data, AI-specific such as accuracy, hallucination and human oversight), and missing non-functional requirements.
Return findings ranked Critical / Major / Minor, each with: the section it refers to, the problem, why it matters, and a suggested fix.
End with a list of open questions that only the PRD owner can answer.
Not rewrite the PRD.
3. Resolve open questions
Show the user the Critical and Major findings in a short list.
If the user is present, ask the most important open questions (up to 4) with AskUserQuestion. If not, carry them forward as open questions.
4. Update the PRD (subagent: prd-updater)

For each answer the user confirmed, call the Agent tool with subagent_type: "prd-updater".
Run the calls one at a time, never in parallel, because they edit the same file.
Give each call: the PRD path, the question number, the question, the user's answer in their words, and the section to update.
Edit the original PRD. Never create a copy or a second PRD file.
Don't apply findings the user hasn't confirmed; list them as still open.
5. Report back
Say what changed in the PRD, the number of findings by severity, and what is still open. Keep it short; don't repeat the whole critique.