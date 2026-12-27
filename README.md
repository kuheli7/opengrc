# openGRC

AI-assisted internal audit: a self-hosted web app that follows one audit from start to finish for a single organization.

Project -> Objectives -> Risks and Controls -> Control Tests (samples with evidence) -> Issues -> Actions -> Report

The core app works fully without AI. AI only suggests; a person accepts or edits every output before it is saved.

**Status:** the backend API is ready. The screens and the AI features are being built.

## Run it

You need Docker Desktop.

    docker compose up

In a second terminal, create your login (first time only):

    docker compose exec web python manage.py createsuperuser

Then open the admin page below, add an organization, and choose it and a role for your user. Without an organization you can log in but see no data.

- App: http://localhost:3000
- API and its docs: http://localhost:8000/api/docs
- Admin (add organizations and users): http://localhost:8000/admin/
- Test inbox for emails: http://localhost:8025

After you pull new code, run `docker compose up --build`.

No `.env` file is needed to start. To use the AI features, copy `.env.example` to `.env` and add your Groq key. Never commit `.env`.

## Before you open a PR

Run the same checks as CI:

    docker compose exec web ruff check .
    docker compose exec web ruff format .
    docker compose exec web pytest --cov

Each app needs at least 70% test coverage.

## Working on the screens

You need Node 22. Keep Django running with `docker compose up web`, then in a second terminal:

    cd frontend
    npm install
    npm run dev

Open http://localhost:3000. The page updates when you save a file. If the port is taken, stop the Docker version with `docker compose stop frontend`. Before a PR, run `npm run lint` and `npm run build`.

## Folders

| Folder | What goes in it |
|---|---|
| `accounts/` | Organizations, users, roles, permissions, history, the service layer |
| `config/` | Project types: labels, rating scales, testing rounds, custom fields |
| `audits/` | Projects, objectives, risks, controls, tests, samples, sign-offs, search |
| `evidence/` | Uploaded files and the 6 CSV checks |
| `issues/` | Issues, actions, reminders |
| `reports/` | Word and Excel exports |
| `ai/` | AI pipeline, the 7 AI features, run log, scorer, `SCORES.md` |
| `demo/` | `seed_demo` and the made-up company data |
| `frontend/` | The Next.js app. How it calls Django: [docs/api.md](docs/api.md) |
| `opengrc/` | Django settings and the main API file |

## How we work

1. Branch from `main`, for example `evidence/csv-checks`. Open a PR; the lead reviews and merges.
2. Stay in your own area. Ask first if you need to change someone else's.
3. The audit rules (sign-offs, project settings) are in [docs/rules.md](docs/rules.md).
4. Every model that belongs to an organization extends `OrgModel` (in `accounts/models.py`).
5. Read and save records with `accounts/services.py` (`visible`, `find`, `create`, `update`, `delete`), never with `Model.objects` directly. It checks the role and organization and records history.
6. Adding a package? Pin its version in `requirements.txt` and run `docker compose build`.
