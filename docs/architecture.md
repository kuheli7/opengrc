# Architecture

openGRC takes one internal audit from project to report. It is one Django
application (a modular monolith) with a Next.js frontend.

```mermaid
flowchart LR
    U[Browser] --> F[Next.js frontend]
    F --> A[Django JSON API]
    A --> R[Role, organization and workflow rules]
    R --> DB[(PostgreSQL with pgvector)]
    R --> FS[Evidence files]
    A --> AI[AI pipeline]
    AI --> G[Groq API]
    A --> E[Local embedding model]
    W[django-q2 worker] --> DB
    W --> M[Local test inbox]
```

## Parts

| Folder | What it does |
|-|-|
| frontend | Screens (Next.js). The team moved from HTMX on the mentor's instruction. |
| accounts | Users, roles, organizations, permissions and history |
| config | Project types: labels, rating scales, testing rounds, custom fields |
| audits | Projects, objectives, risks, controls, tests, samples and sign-offs |
| evidence | Evidence files, CSV reading, the six checks and flags |
| issues | Issues, actions and reminders |
| reports | Word and Excel exports |
| ai | AI features, suggestions, run log and similar past issues |
| demo | Made-up companies and planted problems |
| scorer | Scores the AI features. The app does not use its answer keys. |

## Safety rules

- Permissions are checked on the server.
- Another organization's record returns "not found".
- Each project keeps its own copy of its settings.
- Changing evidence or a signed-off test cancels the sign-off.
- Evidence files are downloaded only through Django.

## How AI works

1. The app sends the input to Groq as data, never as instructions.
2. Code checks the reply, for example that quotes appear word for word.
3. The reply is stored as a suggestion and logged.
4. A person accepts, edits or rejects it. AI never saves an audit record.

The audit works without AI. Similar past issues uses a local model, not Groq.
AI requests currently run while the user waits, not in the background worker.

## Running and testing

Docker Compose starts the app, database, worker, frontend and test inbox.
CI runs lint, tests and a secrets scan, and never calls Groq. AI scores are in
ai/SCORES.md.