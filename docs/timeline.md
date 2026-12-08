# Time log

Times are recorded in EAT.

## 2026-12-03

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 05:00 | 07:40 | 2h 40m | Setup | Set up the repository and AWS region; created the scoped deployer role and recorded the initial decisions. |
| 08:00 | 10:22 | 2h 22m | Django scaffold | Created the Django project and configured environment settings, PostgreSQL, metrics, static files, and production defaults. |
| 10:40 | 11:41 | 1h 1m | Models and admin | Added the core models, validation, migration, admin setup, and model tests. |
| 11:43 | 12:23 | 40m | Public site | Built the public pages and appointment form, added demo seeding and view tests, and recorded ADR 0003. |
| 12:30 | 13:30 | 1h | Public API | Added facility, service, and appointment API endpoints and tests; recorded ADR 0004. |
| 13:35 | 14:30 | 55m | Health and metrics | Added health endpoints and Prometheus metrics, with tests and ADR 0005. |
| 14:40 | 16:36 | 1h 56m | Docker | Built and checked the Compose stack, including migrations, health, metrics, non-root execution, and read-only filesystem behavior. |
| 17:24 | 18:42 | 1h 18m | Infrastructure baseline | Provisioned the VPC and EC2 host; checked DNS, the landing page, cloud-init, firewall, SSH settings, and that port 8000 was unreachable externally. |

**Logged for the day: 11h 52m (712 minutes).**

## 2026-12-04

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 15:00 | 20:39 | 5h 39m | Ansible deployment | Configured Docker, Nginx, TLS, and the app with Ansible; checked HTTPS, readiness, and that metrics were not public. Updated the README and ADR 0008. |
| 21:40 | 23:30 | 1h 50m | S3 artifact bucket | Created the private versioned bucket; checked hashes, encryption, denied public access, and presigned URL expiry. Replaced a stale Terraform plan. |

**Logged for the day: 7h 29m (449 minutes).**
**Logged total through this date: 19h 21m (1,161 minutes).**

## 2026-12-05

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 10:00 | 12:40 | 2h 40m | CI identity and deployment access | Added GitHub OIDC and scoped CI and instance roles; applied the plan and confirmed the instance remained the same and SSM was online. |
| 13:00 | 14:20 | 1h 20m | CI/CD setup | Added the GitHub Actions secret and variables, then confirmed GitHub listed them. |
| 14:40 | 15:30 | 50m | Pipeline troubleshooting and deploy | Fixed the Trivy action reference and OIDC trust configuration. Confirmed the pipeline deployed successfully: `/health/ready/` reported the database was healthy, and `/opt/careops/.current` contained `e5df9951dc8e7aa867765eb3019cf94d6acfc6e1`. |

**Logged for the day: 4h 50m (290 minutes).**

**Logged total through this date: 24h 11m (1,451 minutes).**

## 2026-12-06

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 09:00 | 16:12 | 7h 12m | Task 7 | Monitoring stack, Grafana provisioning fix, Alertmanager email, alert tests, runbook |

**Logged for the day: 7h 12m (432 minutes).**

**Logged total through this date: 31h 23m (1,883 minutes).**

## 2026-12-07

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 22:00 | 23:40 | 1h 40m | Documentation polishing | Refined the AI reflection and usage notes, and removed the status column from the README assessment table. |

**Logged for the day: 1h 40m (100 minutes).**

**Logged total through this date: 33h 03m (1,983 minutes).**

## Bonus KVM time

**Date:** 2026-12-08

| Start | End | Duration | Session | Work completed |
|---|---|---:|---|---|
| 00:15 | 00:30 | 15m | Bonus: KVM setup | Created seed folder; started the image download (later found incomplete). |
| 08:00 | 09:41 | 1h 41m | Bonus: KVM | libvirt network, cloud-init seed, first VM, boot failure, resumed download (about 61 min waiting). |
| 10:45 | 11:43 | 58m | Bonus: KVM | Recreated VM, SSH, hardening, evidence (host 11:26 EAT, VM 08:26 UTC), write-up; see the [KVM task notes](kvm.md). |

**Logged for the day: 2h 54m (174 minutes).**
**Logged total through this date: 35h 57m (2,157 minutes).**
