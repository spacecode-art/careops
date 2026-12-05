# Time log

Times are real, not rounded. All times are in EAT.

## 2026-12-03

| Start | End | Task | What I did |
|---|---|---|---|
| 05:00 | 07:40 | Setup | Initialized the repository and remote, chose AWS eu-west-1, set up the scoped deployer role, and recorded the region and role decisions in ADRs. |
| 08:00 | 10:22 | Django scaffold | Created the Django project and core app, pinned dependencies, and configured environment-based settings, PostgreSQL, Prometheus, WhiteNoise, static files, and production defaults. |
| 10:40 | 11:41 | Models and admin | Added Facility, Department, Service, and Appointment models, validation and database constraints; created the initial migration, configured Django Admin, and added model tests. |
| 11:43 | 12:23 | Public site | Added server-rendered home, facility, service, and appointment pages; appointment form validation; demo seed command; templates and static assets; view tests; and ADR 0003. |
| 12:30 | 13:30 | Public API | Added API settings, serializers, facility and service endpoints, public appointment submission, API tests, and ADR 0004. |
| 13:35 | 14:30 | Health and metrics | Added liveness and readiness endpoints, Prometheus metrics wiring, health/metrics tests, and ADR 0005. |
| 14:40 | 16:36 | Docker | Added and validated the Dockerfile and Compose setup; built and started the app, database, and migration services; checked container health, migrations, readiness, and metrics; verified the app runs as a non-root user with a read-only filesystem and no `.env` in the image; tested readiness and liveness while PostgreSQL was stopped; seeded demo data and created a local superuser. |
| 17:24 | 18:42 | Terraform infrastructure baseline | Provisioned the VPC, EC2 host, security group, and Elastic IP; checked DNS and the Nginx landing page; verified cloud-init completion, firewall rules, and SSH hardening over SSH; confirmed port 8000 was not reachable from my client. |

## 2026-12-04

| Start | End | Task | What I did |
|---|---|---|---|
| 15:00 | 20:39 | Ansible deployment and docs | Deployed Docker, Nginx, and the Django app with Ansible; verified HTTP redirects to HTTPS, the site returns HTTP/2 200, `/metrics` is blocked, and readiness reports the database is healthy. Updated and reviewed the README deployment steps, AI-use notes, and ADR 0008. |
| 21:40 | 23:30 | Task 4: S3 artifact bucket | Provisioned the private, versioned S3 bucket; checked object hashes and encryption, confirmed anonymous access returned 403, and verified a presigned URL expired (200 before expiry, 403 afterward). Replaced a stale Terraform plan with a fresh plan. |

**Total through 2026-12-04:** 19 hours 21 minutes (1,161 minutes).

## 2026-12-05

| Start | End | Task | What I did |
|---|---|---|---|
| 10:00 | 12:40 | Task 6: CI identity and deployment access | Added GitHub OIDC trust and scoped CI/instance roles, attached the instance profile, and selected SSM for deployments. Applied the Terraform plan (7 added, 1 changed, 0 destroyed), confirmed the instance ID was unchanged, and verified SSM reported `Online`. |
| 13:00 | 14:20 | Task 6: CI/CD pipeline | Set the GitHub Actions role secret and instance and bucket variables, then checked that GitHub listed the expected secret and variables. |

**Total through 2026-12-05:** 23 hours 21 minutes (1,401 minutes).
