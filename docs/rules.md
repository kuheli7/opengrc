# Audit rules

Confirmed by our mentor on 24 December 2026. The server enforces all of them.

## 1. Sign-off

- An Auditor, Project Manager or Admin can perform a test. A different Project Manager or Admin signs it off.
- An Admin can sign off as an override. It is saved as `admin_override` and shown in the history and reports.
- Nobody, including an Admin, can sign off a test they performed. This includes the assigned tester and anyone whose history shows a change to the test result, its conclusion or a sample result.
- The test needs a result and a conclusion. A failed test also needs a linked issue or a reason why there is none. Only one sign-off can be valid at a time.

## 2. A change cancels the sign-off

- Changing the test, its samples, evidence or flags cancels the sign-off. This includes replacing or removing evidence, running CSV checks that save files and changing a flag's status.
- The old sign-off is kept, with who changed it, when and why. The test then needs a new sign-off.
- Use `accounts/services.py` for `create`, `update` and `delete`. It calls `after_change` when a save changes values and before deletion. Saving unchanged values keeps the sign-off.
- Reviewing an AI suggestion alone leaves the test unchanged. Saving a change to the test cancels the sign-off.
- For a new record linked directly to a test, follow the evidence model. A test checks for `after_change`.

      def after_change(self, user, reason):
          self.test.after_change(user, reason)

## 3. Each project keeps its own settings

- The type name, labels, rating scales, testing rounds, custom fields and CSV limits are copied into the project when it is created.
- Screens get `settings` from `GET /api/projects` or `GET /api/projects/{id}`. Exports and the issue and summary writers use `project.settings`. Read the saved project's own copy.
- Editing a project type only affects new projects.

## Tests

`audits/tests/test_sign_offs.py` tests all three rules. `evidence/tests/test_evidence_sign_off.py` tests that adding, replacing and removing evidence each cancel the sign-off.
