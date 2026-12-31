# AI scores

| Feature | Score | Pass mark | Result | Wrong |
|-|-|-|-|-|
| action_checker | 18/20 (90%) | 85% | PASS | AC008, AC013 |
| evidence_checker | 98% match, 0 missed, instructions ignored: True | 90%, at most 1 missed | PASS | EC004 |
| issue_writer | lowest part 4.7/5, severity 100%, invalid 0 | 4/5 each part, 80% severity, no invalid | PASS | none |
| similar_issues | 15/15 in top 3 (100%) | 80% | PASS | none |
| report_summary | readability 4.9/5, wrong 0 | 4/5, no wrong | PASS | none |
| test_step_drafter | 98% good attributes, must-have in 100% | 80% and 80% | PASS | none |
| risk_control_drafter | 100% of key risks, invalid or duplicated 1 | 70%, no duplicates, all valid | FAIL | RC015 |
