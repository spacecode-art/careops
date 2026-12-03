# ADR 0002: Work through a scoped IAM role

Status: accepted

## Context
My CLI user has broad access. Terraform and the pipeline should not run with it.

## Decision
Create `careops-deployer`. Only my IAM user can assume it, sessions last one hour. It allows EC2 actions in eu-west-1 only and S3 actions on buckets named `careops-*`. No IAM permissions yet.

## Why
Short-lived credentials, a limited blast radius, and a mistake cannot touch other buckets or regions.

## Consequences
I will add a narrow IAM statement later, when EC2 needs an instance profile and GitHub Actions needs OIDC, and update this ADR then.