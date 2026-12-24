# Calling Django from Next.js

All endpoints, with their fields, are listed at http://localhost:8000/api/docs while Django is running.

## 1. Send `/api` calls to Django

In `frontend/next.config`:

    async rewrites() {
      return [{ source: "/api/:path*", destination: "http://localhost:8000/api/:path*" }];
    }

Then call `/api/...` from the browser as if it were part of the Next.js app. The login cookie works by itself, so do not store tokens in `localStorage`.

## 2. Log in

1. `GET /api/auth/csrf` (sets the `csrftoken` cookie)
2. `POST /api/auth/login` with `{"username": "...", "password": "..."}`
3. `GET /api/auth/me` gives the user, role and organization
4. `POST /api/auth/logout`

## 3. Every POST and PATCH needs the CSRF header

Read the cookie each time, because it changes at login:

    const token = document.cookie.match(/csrftoken=([^;]+)/)?.[1];
    fetch("/api/auth/logout", { method: "POST", headers: { "X-CSRFToken": token } });

## 4. Errors

| Status | Meaning | Show the user |
|---|---|---|
| 401 | Not logged in | The login page |
| 403 | Their role cannot do this, or the CSRF header is missing | "You don't have permission" |
| 404 | Not found, or it belongs to another organization | "Not found" |
| 422 | A value is wrong. `detail` is a list with `loc` and `msg` | `msg`, next to the field |

For 422, the **last** item of `loc` is the field, for example `["title"]` or `["body", "data", "title"]`. An empty `loc` means the message is about the whole form.

Hiding a button is not security. Django checks every permission again.
