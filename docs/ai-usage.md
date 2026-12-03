# AI usage

I used Claude (Anthropic) as a pairing assistant throughout. I ran every command myself, reviewed every file before committing, and made the final calls. This file is updated after each task.

## How the work ran
I did not use a spec framework. I wrote the project brief first, then worked task by task: ask for a plan, build one feature on its own branch, review the diff, open a pull request. Claude proposed code and configuration; I executed it and reported back what happened.

## Per task

### Planning
- Used for: turning the assessment into one connected pipeline (app, container, VM, storage, IaC, CI/CD, monitoring), and trimming the app scope.
- Decided by me: AWS, Django + PostgreSQL, the CareOps idea, region.

### Task 1
- Used for: Django scaffold and environment-based settings; models, admin and model tests; public views, templates, appointment form, seed command and view tests; the AWS deployer role and policy; health endpoints, metrics wiring and their tests.
- Wrong or incomplete: the first Git flow I was given committed straight to `main` with no remote. I rejected it and required one branch per feature with pull requests.
- Checked by me: From the repository root, ran the following commands; migrations, checks, tests, and demo-data seeding succeeded:

  ```text
  cd app
  python manage.py makemigrations core
  python manage.py migrate
  python manage.py check
  python manage.py test
  python manage.py createsuperuser  # local only
  python manage.py seed_demo
  python manage.py runserver
  ```

  Opened `/admin/` and manually added a facility with a department, a service, and an appointment. I also checked the health and monitoring endpoints locally: both liveness and readiness returned HTTP 200 while PostgreSQL was running. After stopping the database container, readiness returned HTTP 503 with the database check marked as failed, while liveness still returned HTTP 200. I started the database container again and fetched `/metrics`; the response included Prometheus Python runtime and process metrics.

### Task 2
- Used for: drafting the Dockerfile and Compose setup, comparing worker and container security options, and creating the README architecture diagram in Mermaid syntax.
- Checked by me: From `app/`, I ran these commands to validate and start the Compose stack, inspect its security settings, and check health and metrics:

  ```sh
  docker compose config -q && echo "compose file ok"
  docker compose up -d --build
  docker compose ps
  docker compose logs migrate | tail -5
  curl -i localhost:8000/health/ready/
  docker compose exec web python manage.py seed_demo
  docker compose exec web python manage.py createsuperuser
  docker compose exec web id
  docker compose exec web ls -a /app
  docker compose exec web touch /app/x
  docker images careops-web
  docker compose stop db && curl -i localhost:8000/health/ready/; curl -i localhost:8000/health/live/
  docker compose start db
  curl -s localhost:8000/metrics | grep -c django_http
  docker compose down
  ```

  The web container ran as `uid=10001(app)`, and `/app` contained the application files but no `.env` file. The write attempt failed because the filesystem is read-only. Docker reported the `careops-web:local` image at 189 MB. When I stopped PostgreSQL, readiness returned HTTP 503 with the database check marked as failed, while liveness stayed at HTTP 200. After restarting PostgreSQL, the metrics check counted 442 Django HTTP metric series. `docker compose down` removed the containers and network while retaining the database volume because I did not pass `-v`.
