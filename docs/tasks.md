# Task notes

## Task 1: Version control and web app

I changed the suggested Git flow to one feature branch and PR at a time. DRF does not call a model's `clean()` automatically, so I call it from the serializer.

**Where:** `app/`, git history, ADR 0003, 0004

## Task 2: Docker

I kept Gunicorn to one worker so metrics and throttle counters stay accurate. The container runs as non-root, read-only, with capabilities dropped.

**Where:** `docker/`, `docker-compose.yml`, ADR 0006

## Task 3: Cloud infrastructure

Cloud-init needed internet before the Elastic IP attached, so I set `map_public_ip_on_launch`. I once SSHed to my own IP by mistake. I also had to move Ansible's secrets file to a location it loads, escape `$` in the Django key for Compose, and stop Certbot and Ansible from overwriting the same Nginx file. The second Ansible run had removed TLS.

**Where:** `infra/terraform/`, `infra/ansible/`, ADR 0007, 0008

## Task 4: Cloud storage

A saved plan missed a new output, so `terraform output` failed until I refreshed state. Presigned URLs contain temporary credentials, so I left them out of the docs.

**Where:** `infra/terraform/storage.tf`, ADR 0009

## Task 5: Infrastructure as code

Tasks 3 and 5 share a Terraform stack, so the evidence is spread across files. Terraform state is local.

**Where:** `infra/terraform/`, ADR 0007

## Task 6: CI/CD

The OIDC subject format blocked the first deploy. A Trivy tag no longer existed, and the base image had CVEs to address. Later, I changed the database password in `secrets.yml`, which left the database and `.env` out of sync, so both the deploy and the rollback failed. I SSHed into the server during the live incident and read the database container's logs, which showed a password authentication failure. I changed the database user's password to match, re-ran the failed job, and it worked.

**Where:** `.github/workflows/ci-cd.yml`, `infra/iam/`, ADR 0010, 0011

## Task 7: SRE

Grafana provisioning had an empty `dashboards.yml`; the inhibit rule was missing on the server; and `SiteUnreachable` fired during a database outage.

**Where:** `monitoring/`, `docs/runbook.md`, ADR 0012

## Bonus: KVM

Completed; see the [KVM task notes](kvm.md) and its linked evidence.
