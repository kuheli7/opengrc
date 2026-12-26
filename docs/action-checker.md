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

There are 20 cases in ai/tests/action_checker/cases.jsonl. The expected answers are
in answers.jsonl, which only the scorer reads. One case hides an instruction
inside the evidence, and the expected answer is reject.

Pass mark: at least 85% of verdicts match. The score is not measured yet.

## Without AI

A person can review the submitted fix and its evidence directly.