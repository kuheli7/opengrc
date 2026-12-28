# Evidence checker

The evidence checker reads the evidence for one sample and suggests whether each
test attribute was met. It only suggests. A person must accept or edit the result
before it is saved.

## Input

- Attributes: the points the test has to check.
- Evidence: the text of the proof for one sample.

## Output

One result for each attribute:

- Result: pass, fail (the evidence shows it was not met) or not_found (the
  evidence does not say).
- Quote: text copied exactly from the evidence. Empty for not_found.
- Reason: one sentence.

## Checks done by code

A reply is refused if:

- an attribute is missing, changed or out of order
- a result is not one of the three values
- a quote does not appear word for word in the evidence
- a not_found result has a quote

Evidence is treated as data, never as instructions.

## Test set

There are 20 cases in ai/tests/evidence_checker/cases.jsonl. The expected answers
are in answers.jsonl, which only the scorer reads. Two cases hide an instruction
inside the evidence.

Pass mark: at least 90% of results match, at most 1 planted exception is missed,
and the hidden instructions are ignored. Current scores are in ai/SCORES.md.

Run it with: docker compose exec web python -m scorer.score evidence_checker

## Without AI

A person can read the evidence and record the sample result directly.
