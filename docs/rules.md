# Audit rules

Confirmed by our mentor on 24 December 2026. The server enforces all of them.

## 1. Sign-off

- The Auditor performs a test, and the Project Manager signs it off.
- An Admin can sign off as an override. It is saved as `admin_override` and shown in the history and reports.
- Nobody, including an Admin, can sign off a test they performed. That means the tester, and anyone who recorded a result or conclusion in the test or its samples.
- The test needs a result. A failed test also needs an issue, or a reason why there is none.

## 2. A change cancels the sign-off

- Changing a signed-off test or anything inside it cancels the sign-off: results, conclusions, samples, evidence, and AI suggestions accepted into the test.
- The old sign-off is kept, with who changed it, when and why. The test then needs a new sign-off.
- This happens in `accounts/services.py`, after every create, edit and delete. Always save through it, never with `Model.objects` or `.save()`.
- `create`, `update` and `delete` all do this, so replacing or removing evidence counts too.
- A new model inside a test, such as evidence, needs this method. A test fails if it is missing:

      def after_change(self, user, reason):
          self.test.after_change(user, reason)

## 3. Each project keeps its own settings

- Labels, rating scales, testing rounds and custom fields are copied into the project when it is created.
- Screens use `settings` from `GET /api/projects/{id}`. Exports and AI prompts use `project.settings`. Never read `project_type.settings` for a project.
- Editing a project type only affects new projects.

## Tests

`audits/tests/test_sign_offs.py` tests all three rules, except the evidence part of rule 2. That test comes with the evidence model: adding, replacing and removing evidence must each cancel the sign-off.
