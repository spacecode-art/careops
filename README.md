# CareOps

A small healthcare facility directory built with Django and PostgreSQL. Visitors browse facilities and services and send appointment requests. Staff manage everything through Django Admin.

The app is deliberately small. This repo is my DevOps assessment for Savannah Informatics, so most of the effort goes into containers, AWS, automation, CI/CD and monitoring rather than features. All data is synthetic. There are no real patient records.

## How the assessment maps to this repo

| Task | What | Where | Status |
|---|---|---|---|
| 1 | Version control, web app + database | `app/`, git history | In progress |
| 2 | Docker | `docker/` | Done |
| 3 | EC2, SSH, static IP, Nginx, cloud-init | `infra/ansible/` | Not started |
| 4 | S3 storage and access control | `infra/` | Not started |
| 5 | Infrastructure as code (Terraform) | `infra/terraform/` | Not started |
| 6 | CI/CD with GitHub Actions | `.github/workflows/` | Not started |
| 7 | Monitoring, alerts, incident response | `monitoring/`, `docs/runbook.md` | Not started |
| Bonus | KVM virtual machine | `docs/` | Not started |

## Stack

Django 5.2, Django REST Framework, PostgreSQL, Gunicorn, Nginx, Docker, AWS (eu-west-1), Terraform, Ansible, GitHub Actions, Prometheus, Grafana.

## Run it locally

Needs Python 3.11+ and Docker (for Postgres).

    git clone git@github.com:<your-username>/careops.git && cd careops
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r app/requirements.txt
    cp .env.example .env        # then put a real DJANGO_SECRET_KEY in it
    docker run -d --name careops-db -p 127.0.0.1:5432:5432 \
      -e POSTGRES_USER=careops -e POSTGRES_PASSWORD=careops -e POSTGRES_DB=careops \
      postgres:16-alpine
    cd app && python manage.py migrate && python manage.py runserver

Or from the repository root with Docker Compose, which starts the app and PostgreSQL and runs migrations before the app starts:

    cp .env.example .env    # set a real DJANGO_SECRET_KEY
    docker compose up -d --build
    docker compose exec web python manage.py seed_demo

## How I work in this repo

- `main` is protected. Every change goes through a short-lived branch and a pull request.
- Commit messages follow `type(scope): summary` (feat, fix, chore, build, ci, docs, test).
- Config comes from environment variables. Nothing secret is committed. `.env.example` has placeholders only.
- Decisions are written down as short ADRs in `docs/adr/`.

## Docs

- `docs/adr/` architecture decision records
- `docs/ai-usage.md` where and how I used AI, per task
- `docs/timeline.md` time actually spent
- `docs/runbook.md` incident response (Task 7)
