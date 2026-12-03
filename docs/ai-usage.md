# AI usage

I used Claude (Anthropic) as a pairing assistant throughout. I ran every command myself, reviewed every file before committing, and made the final calls. This file is updated after each task.

## How the work ran
I did not use a spec framework. I wrote the project brief first, then worked task by task: ask for a plan, build one feature on its own branch, review the diff, open a pull request. Claude proposed code and configuration; I executed it and reported back what happened.

## Per task

### Planning
- Used for: turning the assessment into one connected pipeline (app, container, VM, storage, IaC, CI/CD, monitoring), and trimming the app scope.
- Decided by me: AWS, Django + PostgreSQL, the CareOps idea, region.

### Task 1
- Used for: Django scaffold and environment-based settings; models, admin and model tests; public views, templates, appointment form, seed command and view tests; the AWS deployer role and policy.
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

  Opened `/admin/` and manually added a facility with a department, a service, and an appointment.

