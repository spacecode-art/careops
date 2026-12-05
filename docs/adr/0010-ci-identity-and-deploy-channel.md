# ADR 0010: OIDC for CI identity, SSM for the deploy channel

Status: accepted

## Context
The pipeline (Task 6) must upload build artifacts to S3 and make the server deploy them. GitHub runner IPs change, and SSH is restricted to one admin address. Long-lived AWS keys in GitHub would be a standing risk.

## Decision
- A GitHub OIDC provider and a role, `careops-ci-deploy`. Only workflows on the main branch of this repository can assume it. The repository is identified by owner ID and repository ID, not just by name, so a renamed or recreated repository cannot inherit access. Sessions last one hour.
- The CI role can upload to `releases/*` and run one SSM document on the web instance. It cannot touch bucket settings or other instances.
- The server has its own role, `careops-ec2-instance`. It can read `releases/*` and register with SSM, nothing else.
- Deploys run through SSM Run Command, so port 22 stays closed to the internet.
- The deployer role gets IAM permissions limited to roles named `careops-ci-*` and `careops-ec2-*`, so it cannot edit itself. Its own policy is changed only by my admin user.

## Why
OIDC lets GitHub Actions exchange a short-lived workflow token for AWS credentials, so there are no long-lived AWS keys stored in GitHub. The `sub` trust condition limits that access to this repository's `main` branch, keeping pull requests, forks, and other branches from assuming the deploy role. SSM gives the workflow a managed way to run deployment commands without opening SSH to GitHub's changing runner addresses; SSH remains restricted to my admin IP for manual access. The deployer cannot edit its own policy: IAM changes stay with my default user, and its role-management permissions are limited to the `careops-ci-*` and `careops-ec2-*` prefixes.

## Consequences
- Pull requests and forks get no AWS access, so the deploy job runs only after a merge.
- Trust is by branch, not by a GitHub environment with approvals. That is a future improvement.
- The instance role only works for host processes, because the metadata hop limit is 1 (ADR 0007).
- The deployer role's s3:* is still broad (ADR 0009).
- The deployer role is created by `infra/iam/bootstrap-deployer.sh`, run once by an admin user, and not by Terraform. A role should not manage its own permissions. Anyone reproducing this setup runs that script first.
