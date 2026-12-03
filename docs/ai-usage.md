# AI usage

I used Claude (Anthropic) as a pairing assistant throughout. I ran every command myself, reviewed every file before committing, and made the final calls. This file is updated after each task.

## How the work ran
I did not use a spec framework. I wrote the project brief first, then worked task by task: ask for a plan, build one feature on its own branch, review the diff, open a pull request. Claude proposed code and configuration; I executed it and reported back what happened.

## Per task

### Planning
- Used for: turning the assessment into one connected pipeline (app, container, VM, storage, IaC, CI/CD, monitoring), and trimming the app scope.
- Decided by me: AWS, Django + PostgreSQL, the CareOps idea, region.

### Task 1
- Used for: scaffolding the Django project, the environment-based settings, the AWS role and its policy.
- Checked by me: reviewed the Django scaffold, environment-based settings, and pinned dependencies. Confirmed that the example environment file defines the settings consumed by the app. The core app is still a scaffold: it has no facility models or application routes yet, so I am not claiming those features are implemented. No automated test run is recorded for Task 1.

