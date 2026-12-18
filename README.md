# openGRC

AI-assisted internal audit: a self-hosted web app that follows one audit from start to finish for a single organization.

Project -> Objectives -> Risks and Controls -> Control Tests (samples with evidence) -> Issues -> Actions -> Report

The core app works fully without AI. AI only suggests; a person accepts or edits every output before it is saved.

## Stack
Python 3.12, Django 5.2, HTMX, Bootstrap 5, PostgreSQL with pgvector, django-q2, Docker Compose.

## Run
Coming soon:

    docker compose up
    python manage.py seed_demo --seed 42

## Status
Project skeleton. Work in progress for the Glynac CTF (Dec 2026 cycle).
