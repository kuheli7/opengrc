# Calling Django from Next.js

All endpoints, with their fields, are listed at http://localhost:8000/api/docs while Django is running.

## 1. In a screen

The app handles login, the CSRF header and error messages. Pass paths like `/risks` to `api` and `useApi`. The helper adds `/api`.

    import { api } from "../../lib/api";
    import { useApi } from "../../lib/useApi";
    import { useProject, useUser } from "../../components/Session";
    import { Choice, CustomFields, Form, MultiChoice, Text } from "../../components/Form";
    import { DraftBar, useDraft } from "../../components/AiDraft";

**Show data.** `project` is the one chosen in the sidebar, or `null` if there are none. `inProject` gives the address for that project, so the list loads again when it changes. Without a project, `inProject` returns `null` for the audit team. A Business User gets the path unchanged. Only request lists they can view, such as `/issues` and `/actions`.

    const { project, label, inProject } = useProject();
    const { user, can } = useUser();
    const { data, error, loading, reload } = useApi(can("view", "risk") ? inProject("/risks") : null);

**Use the project's own words and scales.** `label("risk")` gives "Risk" and `label("risk", "many")` gives "Risks", or whatever this project calls them. The names are `project`, `objective`, `risk`, `control`, `test`, `sample`, `issue` and `action`. The scales, rounds and custom fields are in `project.settings`.

**Save.** `Form` sends the values, shows what Django says is wrong and marks the field. `CustomFields` adds the project's own fields. For a new risk, pass the selected `objective` from this project and a `close` callback. Show the form only when both are available and `can("create", "risk")` is true.

    async function saveRisk(values) {
      const body = { ...values, objective_id: objective.id };
      await api("/risks", { method: "POST", body });
      reload();
      close();
    }

    <Form save={saveRisk} onCancel={close}>
      <Text label="Title" name="title" required />
      <Text long label="Description" name="description" />
      <Choice label="Rating" name="rating" options={project.settings.risk_ratings.map((r) => [r, r])} />
      <CustomFields settings={project.settings} kind="risk" />
    </Form>

For a list where you can choose several, use `MultiChoice`. It gives `save` an array of strings and omits the field if nothing is ticked. Use `risks: (values.risks ?? []).map(Number)` for the control's risk IDs.

    <MultiChoice label="Risks" name="risks" options={risks.map((r) => [r.id, r.title])} selected={control?.risks} />

`Form` does not read files.

Without `Form`, catch the error yourself. `error.message` is ready to show. `error.fields.title` is the message for one field.

**More pieces.** `Loaded` shows "Loading…", the error or the empty text for a list. `Rating` colors a rating by its place on the project's scale. `usePeople()` gives the people for choosing an owner or tester. `HistoryList` shows who changed what, for a project or for one record. For example, use `<HistoryList path="/history?model=risk&object_id=3" />`. `AuditProgress` shows how far the chosen project is. See `frontend/app/history` for `HistoryList` and `frontend/app/report` for `AuditProgress`.

**Upload a file.** Pass the form data as it is. The evidence form needs `test_id`, `title` and `file` (up to 5 MB). `sample_id` is optional.

    await api("/evidence", { method: "POST", body: new FormData(form) });

**Fill a form with an AI draft.** `DraftBar` fills matching fields and skips output with no box. For the report, use `useDraft("summary_")` to match names like `summary_overview`.

    const ai = useDraft();
    <Form save={save} onCancel={cancel}>
      <DraftBar ai={ai} path={`/tests/${test.id}/issue-draft`}>...</DraftBar>
      <Text label="Title" name="title" />
    </Form>

Django stores the suggestion and logs the run. The audit record changes only when the person saves the form. In `save`, call `await ai.saved(values)` after the record is saved. In `cancel`, call `ai.reject()`. This tells Django if the draft was accepted, edited or rejected.

If the AI fails, the form shows why, and the person writes it themselves.

These calls need no body. Both return `id`, `feature`, `status`, `output` and `error`. Check for a null `output` even on a successful HTTP response.

- `POST /tests/{id}/issue-draft` requires a failed test and permission to create issues.
- `POST /projects/{id}/summary-draft` requires permission to edit the project.

**Check a submitted fix with AI.** `POST /actions/{id}/fix-check` returns the same fields. Its `output` contains a `verdict` (`accept` or `reject`), a `reason` and `quotes` from the proof. An AI check needs proof. Only an Admin or Project Manager who did not submit the fix can ask.

Save the person's decision with `POST /actions/{id}/review`. Send `{"accept": true}` or `{"accept": false, "reason": "..."}`. Then use the suggestion ID for `POST /ai/drafts/{id}/review`. There, set `accept` to true if the person agreed with the AI, even if both rejected the fix.

**Hide a button the role cannot use.** The names are in `accounts/permissions.py`.

    {can("create", "risk") && <button>Add</button>}

Hiding a button is not security. Django checks every permission again.

After you add or edit a project, call `reloadProjects()` from `useProject()`, so the sidebar shows it.

## 2. How it works

- `frontend/next.config.mjs` sends `/api/...` to Django, so the login cookie works by itself. Do not store tokens in `localStorage`.
- `frontend/lib/api.js` reads the CSRF cookie before every POST, PATCH and DELETE, because it changes at login.
- `frontend/components/Session.js` asks `/api/auth/me` who is logged in. Without a login, every page goes to `/login`.

## 3. The login endpoints

1. `GET /api/auth/csrf` (sets the `csrftoken` cookie)
2. `POST /api/auth/login` with `{"username": "...", "password": "..."}` and the `X-CSRFToken` header
3. `GET /api/auth/me` gives the user, role, organization and permissions
4. `POST /api/auth/logout` with the current `X-CSRFToken` header

## 4. Errors

| Status | Meaning | Show the user |
|---|---|---|
| 401 | Not logged in or wrong credentials | The login page, or the error on a failed login |
| 403 | Their role cannot do this, or the CSRF header is missing | "You don't have permission to do this." |
| 404 | Not found, or it belongs to another organization | "Not found." |
| 422 | A value is wrong. `detail` is a list with `loc` and `msg` | The messages below the fields. Matching fields are marked. |

For 422, `api.js` uses the **last string** in `loc` as the field, for example `["title"]` or `["body", "data", "title"]`. An empty `loc` means the message is about the whole form.
