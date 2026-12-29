# Report summary writer

Writes a first draft of the summary at the top of the audit report. It only suggests: a person accepts or edits the draft before it is saved.

## Input

`POST /api/projects/{id}/summary-draft` reads it from the saved records, and works only for people who can save the summary. The project's own labels (such as "Finding" instead of "Issue"), the project and its objectives, the tests with their results, the issues, the actions, the project's own severity levels, today's date, and the facts: every count, worked out by our code.

## Output

| Part | What it says |
|---|---|
| Overview | How the audit went |
| Main issues | The most serious open issues |
| Next steps | What still has to be done, and what is late |

## The AI never writes a number

It writes a placeholder, and our code puts in the real count:

    {tests_failed} of {tests_finished} finished tests failed.
    2 of 6 finished tests failed.

Each severity level has two counts: all issues (`{severity_High}`) and only the open ones (`{severity_High_open}`). Test counts cover every round, so a control that was tested twice counts as two tests.

It points to a record with its reference, such as `[I1]` for an issue, `[A2]` for an action or `[T3]` for a test.

## Checks done by code

The AI sometimes forgets the brackets and writes I1. If that record exists, the code adds them.

A draft is refused if:

- a part is missing or empty
- it contains a number the AI wrote itself, in digits or in words up to twenty. A name copied word for word, such as "Payables 2026", may keep its number
- a bracket is not closed
- it uses a fact or a reference that does not exist
- it leaves out an open issue at the highest severity level that is still open

The code cannot tell if a fact is used in the right sentence, so a person still reads the draft before accepting it.

All text from the project is treated as data, never as instructions.

## Test set

15 cases in `ai/tests/report_summary/cases.jsonl`. The answers are in `answers.jsonl`, which only the scorer reads: the issues that must be mentioned, and the main message in one sentence. The cases include a clean audit, one that has only just started, a second round, late actions, two different severity scales, two with different labels, and two hidden instructions.

Pass mark: all numbers and references correct, and 4 out of 5 for readability. The latest score is in [ai/SCORES.md](../ai/SCORES.md).

## Without AI

An Admin or a Project Manager types the summary into the project (`summary_overview`, `summary_main_issues` and `summary_next_steps`). It is shown at the top of the Word report, and empty parts are left out.

The report shows the reference of every test, issue and action, such as `I12`, so a reader can find what the summary points to. It is the record's ID, so it never changes.
