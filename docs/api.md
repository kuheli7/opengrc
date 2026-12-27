# Calling Django from Next.js

All endpoints, with their fields, are listed at http://localhost:8000/api/docs while Django is running.

## 1. In a screen

The login, the CSRF header and the error messages are already handled. Use these three:

    import { api } from "../../lib/api";
    import { useApi } from "../../lib/useApi";
    import { useProject, useUser } from "../../components/Session";

**Show data.** `project` is the one chosen in the sidebar, or `null` if there are none. The list loads again when it changes. A Business User never has a project, so for them load `/issues` and `/actions` without it.

    const { project, label } = useProject();
    const { data, error, loading, reload } = useApi(project && `/risks?project=${project.id}`);

**Use the project's own words and scales.** `label("risk")` gives "Risk" and `label("risk", "many")` gives "Risks", or whatever this project calls them. The names are `project`, `objective`, `risk`, `control`, `test`, `sample`, `issue` and `action`. The scales, rounds and custom fields are in `project.settings`.

**Save.** `error.message` is ready to show. `error.fields.title` is the message for one field.

    try {
      await api("/risks", { method: "POST", body: { objective_id: 1, title, rating } });
      reload();
    } catch (error) {
      setError(error.message);
    }

**Upload a file.** Pass the form data as it is.

    await api("/evidence", { method: "POST", body: new FormData(form) });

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
