# openGRC

AI-assisted internal audit: a self-hosted web app that follows one audit from start to finish for a single organization.

Project -> Objectives -> Risks and Controls -> Control Tests (samples with evidence) -> Issues -> Actions -> Report

The core app works fully without AI. AI only suggests; a person accepts or edits every output before it is saved.

**Status:** you can log in, see the dashboard, add evidence, run the CSV checks, work on issues and actions, search, write the summary, download the Word and Excel report, and see the full history. Projects, objectives, risks, controls, tests and sign-offs work through the API. Their screens are being built, so for now those links do not open.

The AI can draft an issue and the report summary, and an issue shows similar issues. The other AI features work through the API and are being added to the screens. Scores: [ai/SCORES.md](ai/SCORES.md).

## Run it

You need Docker Desktop.

    docker compose up

When it is running, load the two made-up companies in a second terminal (first time only):

    docker compose exec web python manage.py seed_demo --seed 42

Open http://localhost:3000 and log in. The password is `demo-pass-2026` for everyone.

| User | Role | Company |
|---|---|---|
| `kestrel_admin` | Admin | Kestrel Supply Co. |
| `kestrel_project_manager` | Project Manager | Kestrel Supply Co. |
| `kestrel_auditor` | Auditor | Kestrel Supply Co. |
| `kestrel_viewer` | Viewer | Kestrel Supply Co. |
| `kestrel_business_user` | Business User | Kestrel Supply Co. |

The second company, Blue Heron Clinics, has the same users with `blueheron_` in front. Neither company can see the other's data.

- API and its docs: http://localhost:8000/api/docs
- Test inbox for the reminder emails: http://localhost:8025

After you pull new code, run `docker compose up --build`.

The demo command does nothing if the companies are already there. To load them again, empty your local database first. This also deletes anything you added yourself:

    docker compose down -v
    docker compose up

No `.env` file is needed to start. To use the AI features, copy `.env.example` to `.env` and add your free Groq key. Never commit `.env`.

### Add your own organization

Create a login for the admin page with `docker compose exec web python manage.py createsuperuser`. Then open http://localhost:8000/admin/, add an organization, and add users with an organization and a role. A user without an organization sees no data.

## Read more

- [User guide](docs/user-guide.md): who can do what, and an audit step by step
- [Permissions](docs/permissions.md): every role and record in one table
- [Audit rules](docs/rules.md): sign-offs and project settings
- [CSV checks](docs/csv-checks.md): the 6 checks and the files they need
- [API guide](docs/api.md): how the screens call Django
- AI features: [evidence checker](docs/evidence-checker.md), [issue writer](docs/issue-writer.md), [action checker](docs/action-checker.md), [report summary](docs/report-summary.md), [similar past issues](docs/similar-issues.md), and the [scores](ai/SCORES.md)
- Architecture: [diagram](docs/architecture.drawio), opens in draw.io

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
| `audits/` | Projects, objectives, risks, controls, tests, samples, sign-offs |
| `evidence/` | Uploaded files and the 6 CSV checks |
| `issues/` | Issues, actions, reminders |
| `reports/` | Word and Excel exports |
| `ai/` | AI pipeline, the 7 AI features, run log, scorer, `SCORES.md` |
| `demo/` | `seed_demo` and the made-up company data |
| `frontend/` | The Next.js app. How it calls Django: [docs/api.md](docs/api.md) |
| `opengrc/` | Django settings, the main API file, search |

## How we work

1. Branch from `main`, for example `evidence/csv-checks`. Open a PR; the lead reviews and merges.
2. Stay in your own area. Ask first if you need to change someone else's.
3. The audit rules (sign-offs, project settings) are in [docs/rules.md](docs/rules.md).
4. Every model that belongs to an organization extends `OrgModel` (in `accounts/models.py`).
5. Read and save records with `accounts/services.py` (`visible`, `find`, `create`, `update`, `delete`), never with `Model.objects` directly. It checks the role and organization and records history.
6. Adding a package? Pin its version in `requirements.txt` and run `docker compose build`.
