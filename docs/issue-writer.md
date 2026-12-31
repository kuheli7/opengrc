# Issue writer

Writes a first draft of an issue from a failed control test. The draft is logged separately. A person checks it before saving the issue.

## Input

`POST /api/tests/{id}/issue-draft` reads the saved test for an Admin, Project Manager or Auditor. It sends the project's labels for controls, tests, samples and issues, the control title, testing round, attributes, conclusion and severity levels. Each sample includes its reference, result and notes.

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
| Tested, exceptions | How many samples were tested and how many were exceptions. Samples marked **Not tested** are excluded from both counts. |

## Checks done by code

The code refuses a draft in these cases.

- a part is missing, a text field is blank or there is an extra part
- the severity is not one of the project's levels
- the tested or exception count is wrong
- a phrase like "2 of 5" or "two of the five samples" does not match the samples
- a number in digits is missing from both the input and the calculated sample counts, including passed and untested samples

The code cannot check every possible sentence, so a person still reads the draft before accepting it.

The prompt tells the AI to treat notes and conclusions as data and ignore instructions in them.

## Test set

20 cases in `ai/tests/issue_writer/cases.jsonl`. The scorer and tests read `answers.jsonl`. The writer does not see the answers. Two cases hide an instruction in the text, one has a sample that was not tested, two use a different severity scale, and two use different labels.

We used these guidelines for the default severity scale.

| Level | When |
|---|---|
| Critical | A large loss or fraud may already have happened |
| High | Money was lost, or an important control does not work |
| Medium | The control failed sometimes, with no loss shown |
| Low | A small or late step with little effect |

Every draft must pass the code checks. Each of the six text fields must average at least 4 out of 5. Severity must be within one level of the expected answer in at least 80% of cases. See [AI scores](../ai/SCORES.md).

## Without AI

An auditor can enter the title, severity and five issue details by hand. The form has no separate sample count fields.
