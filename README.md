# openGRC

openGRC is a self-hosted web app for AI-assisted internal audits. It follows each audit from start to finish and keeps each organization's data separate.

Project -> Objectives -> Risks and Controls -> Control Tests (samples with evidence) -> Issues -> Actions -> Report

You can finish a whole audit without AI, from setting up a project type in **Settings** to downloading the Word and Excel reports.

The AI can draft risks with controls, test steps, issues and the report summary. It can also check evidence and submitted fixes, and show similar issues. People decide what goes into the audit. See [AI scores](ai/SCORES.md).

## Run it

Start Docker Desktop with Docker Compose v2. Open a terminal in the folder that contains `docker-compose.yml`. Keep ports 3000, 8000 and 8025 free. The first build downloads images, packages and the model for similar issues. It needs internet access. You can start without a key or an `.env` file.

    docker compose up --build --wait

This starts the app in the background and runs the database migrations. Once the command finishes, load the demo data in the same terminal.

    docker compose exec web python manage.py seed_demo --seed 42

On a fresh database you should see `Both companies loaded`. The example CSV files are in `demo/output/data/`.

Open http://localhost:3000 and log in as `kestrel_project_manager` to follow the [user guide](docs/user-guide.md). The password is `demo-pass-2026` for all demo users.

| Log in as | Name | Role | Company |
|---|---|---|---|
| `kestrel_admin` | Asha Menon | Admin | Kestrel Supply Co. |
| `kestrel_project_manager` | Rahul Verma | Project Manager | Kestrel Supply Co. |
| `kestrel_auditor` | Priya Nair | Auditor | Kestrel Supply Co. |
| `kestrel_viewer` | Sanjay Iyer | Viewer | Kestrel Supply Co. |
| `kestrel_business_user` | Neha Kapoor | Business User | Kestrel Supply Co. |

The second company, Blue Heron Clinics, uses `blueheron_` in place of `kestrel_`. Neither company can see the other's data.

- API and its docs: http://localhost:8000/api/docs
- Test inbox for the reminder emails: http://localhost:8025

Stop the app with `docker compose down`. This keeps the database. To restart or pick up new code, run `docker compose up --build --wait` again.

The seed command rewrites the demo files each time. If either company already exists, it leaves the database alone. To start over, `docker compose down -v` **deletes the whole local database**, including your own records. Uploaded files stay in `media/`. Then run the startup and seed commands again.

**Optional AI features.** Matching similar issues works locally. For drafts and AI checks, copy `.env.example` to `.env` in the same folder, set `GROQ_API_KEY` and run `docker compose up --wait` again. These features send their inputs to Groq. Never commit `.env`.

### Add your own organization

Create a login for the admin page with `docker compose exec web python manage.py createsuperuser`. Then open http://localhost:8000/admin/, add an organization, and add users with an organization and a role. A user without an organization cannot open the audit workspace. In the app, sign in as an Admin to create the first project type in **Settings**.

## Read more

- [User guide](docs/user-guide.md): who can do what, and an audit step by step
- [Permissions](docs/permissions.md) for the five roles
- [Audit rules](docs/rules.md): sign-offs and project settings
- [CSV checks](docs/csv-checks.md): the 6 checks and the files they need
- [API guide](docs/api.md): how the screens call Django
- AI features: [risk and control drafter](docs/risk-control-drafter.md), [test step drafter](docs/test-step-drafter.md), [evidence checker](docs/evidence-checker.md), [issue writer](docs/issue-writer.md), [action checker](docs/action-checker.md), [report summary](docs/report-summary.md), [similar past issues](docs/similar-issues.md), and the [scores](ai/SCORES.md)
- [Architecture](docs/architecture.md): the parts, the safety rules and how the AI works. The [full diagram](docs/architecture.drawio) opens in draw.io

## Before you open a PR

With the app running, check the backend before opening a PR.

    docker compose exec web ruff check .
    docker compose exec web ruff format --check .
    docker compose exec web python manage.py makemigrations --check --dry-run
    docker compose exec web pytest --cov

CI checks for at least 70% coverage in each of the eight apps listed in `pyproject.toml`.

## Working on the screens

Use Node 22. If the Docker frontend is running, stop it with `docker compose stop frontend` from the project root. Start Django with `docker compose up web`. In a second terminal, start from the project root.

    cd frontend
    npm ci
    npm run dev

Open http://localhost:3000. The page updates when you save a file. Before a PR, run `npm run lint` and `npm run build`.

## Open source we use

| Used for | Packages, model or services | Licence |
|---|---|---|
| Backend | Django, dj-database-url | BSD-3-Clause |
| API and background jobs | django-ninja, django-q2 | MIT |
| Database access | psycopg[binary] | LGPL-3.0-only |
| Vectors in Python | pgvector | MIT |
| Local embeddings | fastembed | Apache-2.0 |
| Embedding model | BAAI/bge-small-en-v1.5 | MIT |
| Excel and Word reports | openpyxl, python-docx | MIT |
| Frontend | next, react, react-dom, tailwindcss, @tailwindcss/turbopack | MIT |
| Frontend checks | eslint, eslint-config-next | MIT |
| Database | PostgreSQL, pgvector extension | PostgreSQL License |
| Test inbox | Mailpit | MIT |

## Folders

| Folder | What goes in it |
|---|---|
| `accounts/` | Organizations, users, roles, permissions, history, the service layer |
| `config/` | Project types: labels, rating scales, testing rounds, custom fields |
| `audits/` | Projects, objectives, risks, controls, tests, samples, sign-offs |
| `evidence/` | Uploaded files and the 6 CSV checks |
| `issues/` | Issues, actions, reminders |
| `reports/` | Word and Excel exports |
| `ai/` | AI pipeline, the 7 AI features, run log, `SCORES.md` |
| `scorer/` | Scores the AI features against the test cases |
| `demo/` | `seed_demo` and the made-up company data |
| `frontend/` | The Next.js app. How it calls Django: [docs/api.md](docs/api.md) |
| `opengrc/` | Django settings, the main API file, search |

## How we work

1. Branch from `main`, for example `evidence/csv-checks`. Open a PR for the lead to review and merge.
2. Stay in your own area. Ask first if you need to change someone else's.
3. The audit rules (sign-offs, project settings) are in [docs/rules.md](docs/rules.md).
4. Audit records that belong to an organization extend `OrgModel` (in `accounts/models.py`).
5. Read and save records with `accounts/services.py` (`visible`, `find`, `create`, `update`, `delete`), never with `Model.objects` directly. It checks the role and organization and records history.
6. Adding a Python package? Pin its version in `requirements.txt` or `requirements-dev.txt` and run `docker compose up --build --wait`.
