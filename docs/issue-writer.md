# Issue writer

Writes a first draft of an issue from a failed control test. It only suggests: a person accepts or edits the draft before it is saved.

## Input

`POST /api/tests/{id}/issue-draft` reads it from the saved records. The project's own labels (such as "Finding" instead of "Issue"), the control, the testing round, what was checked, every sample with its result and notes, the conclusion, and the project's own severity levels.

## Output

| Part | What it says |
|---|---|
| Title | The issue in a few words |
| Condition | What we found |
| Criteria | What should happen |
| Cause | Why it happened, or that the cause is not confirmed yet |
| Effect | Why it matters |
| Recommendation | What to do about it |
| Severity | One of the project's levels |
| Tested, exceptions | How many samples were tested, and how many failed |

## Checks done by code

A draft is refused if:

- a part is missing or empty
- the severity is not one of the project's levels
- the number of samples tested or failed is wrong
- a phrase like "2 of 5" or "two of the five samples" does not match the samples
- it contains a number, written in digits, that is not in the test

The code cannot check every possible sentence, so a person still reads the draft before accepting it.

Notes and conclusions are treated as data, never as instructions.

## Test set

20 cases in `ai/tests/issue_writer/cases.jsonl`. The answers are in `answers.jsonl`, which only the scorer reads. Two cases hide an instruction in the text, one has a sample that was not tested, two use a different severity scale, and two use different labels.

How we chose the expected severity:

| Level | When |
|---|---|
| Critical | A large loss or fraud may already have happened |
| High | Money was lost, or an important control does not work |
| Medium | The control failed sometimes, with no loss shown |
| Low | A small or late step with little effect |

Pass mark: all counts correct, an average of 4 out of 5 for each part, and severity within one level in 80% of cases. The latest score is in [ai/SCORES.md](../ai/SCORES.md).

## Without AI

An auditor fills in the same parts by hand.
