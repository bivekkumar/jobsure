# Spec 4: Score the fit

## Goal
Rank jobs so the best 5 to 10 rise to the top. Fit beats volume: at director level, 10 well-matched applications a week beat 100 random ones.

## Scope
**In scope**
- Two-stage scoring: keyword rules, then AI scoring
- Saving job descriptions by hand for the top jobs
- The YAML settings file for keywords

**Out of scope (handled in other specs)**
- Opening and applying to shortlisted jobs (Spec 5)
- Portal-specific settings (Spec 6)

## Requirements
- Stage 1: score every new job on the fields in the alert email, using keyword rules. Boost words such as AI, Head of Product, team; reject words such as associate or 1-3 years.
- Stage 2: for the top 5 to 10 only, I save the job descriptions by hand, and the Claude API scores each description against a short profile, returning a score from 1 to 10 and a one-line reason.
- Send the Claude API only the job text and a short profile with no contact details.
- The roles that fit: Head of Product, Director, or Group PM in AI, leading 5 to 10 people.
- Store the reason with each score.
- Check scores against my own picks every few weeks, repeating the top-10 test monthly.
- Keep keywords in one YAML config file, so they can change without editing code.

**Learn:** prompt design for scoring, and comparing a simple rule with an AI model.

## Deliverables
A ranked list of new jobs with scores, reasons for the AI-scored jobs, and the YAML config file.

## Dependencies
- Spec 3 (tracker)
- For stage 2: an Anthropic API key and a written profile

## Acceptance criteria
- Over 30 jobs, the top 10 by score match my own top 10 at least 7 times.
- Each AI-scored job has a score from 1 to 10 and a one-line reason stored.
- Only the top 5 to 10 jobs are sent for AI scoring, and the request holds no contact details.
- Changing a keyword in the YAML file changes scoring with no code edit.

## Open questions
- The test needs 30 jobs, but stage 2 scores only the top 5 to 10. Which stage must pass it?
- What score scale do keyword rules use, given Spec 5's metric assumes a score of 7 or higher?
- How are saved descriptions formatted, and how is each matched to its job?
