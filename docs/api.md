# Calling Django from Next.js

All endpoints, with their fields, are listed at http://localhost:8000/api/docs while Django is running.

## 1. In a screen

The login, the CSRF header and the error messages are already handled. Use these:

    import { api } from "../../lib/api";
    import { useApi } from "../../lib/useApi";
    import { useProject, useUser } from "../../components/Session";
    import { Choice, CustomFields, Form, Text } from "../../components/Form";

**Show data.** `project` is the one chosen in the sidebar, or `null` if there are none. `inProject` gives the address for that project, so the list loads again when it changes. A Business User never has a project, and `inProject` handles that too.

    const { project, label, inProject } = useProject();
    const { data, error, loading, reload } = useApi(inProject("/risks"));

**Use the project's own words and scales.** `label("risk")` gives "Risk" and `label("risk", "many")` gives "Risks", or whatever this project calls them. The names are `project`, `objective`, `risk`, `control`, `test`, `sample`, `issue` and `action`. The scales, rounds and custom fields are in `project.settings`.

**Save.** `Form` sends the values, shows what Django says is wrong and marks the field. `CustomFields` adds the project's own fields.

    <Form save={(values) => api("/risks", { method: "POST", body: values })} onCancel={close}>
      <Text label="Title" name="title" required />
      <Text long label="Description" name="description" />
      <Choice label="Rating" name="rating" options={project.settings.risk_ratings.map((r) => [r, r])} />
      <CustomFields settings={project.settings} kind="risk" />
    </Form>

For a list where you can choose several, use `MultiChoice`. It sends text, and nothing at all when nothing is ticked, so change it in `save`: `risks: (values.risks ?? []).map(Number)`.

    <MultiChoice label="Risks" name="risks" options={risks.map((r) => [r.id, r.title])} selected={control?.risks} />

`Form` does not read files.

Without `Form`, catch the error yourself: `error.message` is ready to show, and `error.fields.title` is the message for one field.

**More pieces.** `Loaded` shows "Loading…", the error or the empty text for a list. `Rating` colors a rating by its place on the project's scale. `usePeople()` gives the people for choosing an owner or tester. `HistoryList` shows who changed what, for a project or for one record: `<HistoryList path="/history?model=risk&object_id=3" />`. `AuditProgress` shows how far the chosen project is. The issues and actions screens (`frontend/app/issues`, `frontend/app/actions`) use all of them.

**Upload a file.** Pass the form data as it is.

    await api("/evidence", { method: "POST", body: new FormData(form) });

**Fill a form with an AI draft.** `DraftBar` is the button, and it puts each part of the draft into the box with the same name.

    const ai = useDraft();
    <Form save={save} onCancel={cancel}>
      <DraftBar ai={ai} path={`/tests/${test.id}/issue-draft`}>...</DraftBar>
      <Text label="Title" name="title" />
    </Form>

Nothing is saved until the person saves the form. In `save`, call `await ai.saved(values)` after the record is saved. In `cancel`, call `ai.reject()`. This tells Django if the draft was accepted, edited or rejected.

If the AI fails, the form shows why, and the person writes it themselves.

These addresses give a draft. Django reads the saved records itself, so send nothing else:

- `POST /tests/{id}/issue-draft`
- `POST /projects/{id}/summary-draft`

**Check a submitted fix with AI.** `POST /actions/{id}/fix-check` gives a `verdict` (`accept` or `reject`), a `reason` and `quotes` from the proof. Only a person who may review the fix can ask, and only if there is proof. The action does not change: the person still accepts the fix or sends it back.

Then report it with `POST /ai/drafts/{id}/review`. There, `accept` means that the person agreed with the AI, not that the fix was accepted.

**Hide a button the role cannot use.** The names are in `accounts/permissions.py`.

    const { user, can } = useUser();
    {can("create", "risk") && <button>Add</button>}

Hiding a button is not security. Django checks every permission again.

After you add or edit a project, call `reloadProjects()` from `useProject()`, so the sidebar shows it.

## 2. How it works

- `frontend/next.config.mjs` sends `/api/...` to Django, so the login cookie works by itself. Do not store tokens in `localStorage`.
- `frontend/lib/api.js` reads the CSRF cookie before every POST, PATCH and DELETE, because it changes at login.
- `frontend/components/Session.js` asks `/api/auth/me` who is logged in. Without a login, every page goes to `/login`.

## 3. The login endpoints

1. `GET /api/auth/csrf` (sets the `csrftoken` cookie)
2. `POST /api/auth/login` with `{"username": "...", "password": "..."}`
3. `GET /api/auth/me` gives the user, role, organization and permissions
4. `POST /api/auth/logout`

## 4. Errors

| Status | Meaning | Show the user |
|---|---|---|
| 401 | Not logged in | The login page |
| 403 | Their role cannot do this, or the CSRF header is missing | "You don't have permission" |
| 404 | Not found, or it belongs to another organization | "Not found" |
| 422 | A value is wrong. `detail` is a list with `loc` and `msg` | `msg`, next to the field |

For 422, the **last** item of `loc` is the field, for example `["title"]` or `["body", "data", "title"]`. An empty `loc` means the message is about the whole form.
