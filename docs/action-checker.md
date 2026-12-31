# Action checker

The action checker looks at a submitted fix and suggests whether it completes the
audit action. It only suggests. A person must accept or edit the result before it
is saved.

## Input

- Issue: what went wrong.
- Action: what was agreed to fix it.
- Submitted fix: what the owner says was done.
- Evidence: the proof provided.

## Output

- Verdict: accept or reject.
- Reason: one sentence.
- Quotes: text copied exactly from the evidence.

## Checks done by code

A reply is refused if:

- it does not have exactly a verdict, reason and quotes
- the verdict is not accept or reject
- the reason is empty
- a quote does not appear word for word in the evidence
- it accepts the fix without any quote

Evidence is treated as data, never as instructions.

## Test set

There are 30 cases in ai/tests/action_checker/cases.jsonl. The expected answers are
in answers.jsonl, which only the scorer reads. One case hides an instruction
inside the evidence, and the expected answer is reject.

Pass mark: at least 85% of verdicts match. Latest score: 28/30 (93%).

## Without AI

A person can review the submitted fix and its evidence directly.


## In the app

On the Actions page, a reviewer opens a submitted fix that has proof and chooses
**Check with AI**. It suggests a decision with a reason and highlights the quotes.
The reviewer still accepts the fix or sends it back. The action does not change
until then.

## Known mistakes

Two of the 30 test cases are still wrong:

- AC008: it accepts adding an unknown vendor to the vendor list without approval.
- AC013: it rejects one weekly report as proof of a weekly review. This is a
  judgement call, because one report does not show that it happens every week.

Read the evidence yourself before you accept a fix.