# Report summary writer

Writes a first draft of the summary at the top of the audit report. The draft is logged separately. A person checks it before saving the summary.

## Input

`POST /api/projects/{id}/summary-draft` reads the saved records for an Admin or Project Manager. It uses the project name, labels, objectives, test results, issues, actions, severity levels and today's date. The code works out the counts. An action is late only if it is still open and its due date has passed.

## Output

| Part | What it says |
|---|---|
| Overview | How the audit went |
| Main issues | The most serious open issues |
| Next steps | What still has to be done, and what is late |

## How counts work

The AI writes a placeholder. Our code fills in the count before showing the draft. For example, the first line becomes the second.

    {tests_failed} of {tests_finished} finished tests failed.
    2 of 6 finished tests failed.

Each severity level has two counts. For High, `{severity_High}` counts all issues at that level and `{severity_High_open}` counts only open ones. Test counts cover every round, so a control that was tested twice counts as two tests.

It points to a record with its reference, such as `[I1]` for an issue, `[A2]` for an action or `[T3]` for a test.

## Checks done by code

The AI sometimes forgets the brackets and writes I1. If that record exists, the code adds them.

The code refuses a draft in these cases.

- a part is missing or blank, or there is an extra part
- it gives a number directly in digits or words from zero to twenty. Copied project names and control, issue or action titles can keep numbers. Phrases like "no one" and "needs one" are allowed
- a bracket is not closed
- it uses a fact or a reference that does not exist
- **Main issues** misses the reference of any open issue at the highest severity still open

The code catches opposite words next to a count, such as `{tests_passed} tests failed`, but a person still checks the meaning of the whole sentence.

The prompt tells the AI to treat project text as data and ignore instructions in it.

## Test set

15 cases in `ai/tests/report_summary/cases.jsonl`. The scorer and tests read `answers.jsonl`, which lists required issue references and a one-sentence message for each case. The writer does not see these answers. The cases include a clean audit, one that has only just started, a second round, late actions, two cases with other severity scales, two with different labels and two hidden instructions.

Every summary must pass the code checks and include all required references. Readability must average at least 4 out of 5. The scorer checks the text with the counts filled in. See [AI scores](../ai/SCORES.md).

## Without AI

An Admin or a Project Manager types the summary into the project (`summary_overview`, `summary_main_issues` and `summary_next_steps`). It appears after the project details in the Word report. Empty parts are left out.

The report shows the reference of every test, issue and action, such as `I12`, so a reader can find what the summary points to. It is the record's ID, so it never changes.
