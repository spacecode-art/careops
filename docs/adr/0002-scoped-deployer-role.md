# ADR 0002: Work through a scoped IAM role

Status: accepted

## Context
My CLI user has broad access. Terraform and the pipeline should not run with it.

## Decision
Create `careops-deployer`, assumable by my IAM user for one-hour sessions. Its bootstrap policy allows EC2 actions in `eu-west-1`, S3 actions on `careops-*` buckets, and IAM management of the CI and EC2 roles. The policy is installed by `infra/iam/bootstrap-deployer.sh`, outside Terraform.

## Why
Short-lived credentials limit exposure, and the role avoids using my administrator credentials for Terraform. The EC2 and S3 permissions are still broader than least privilege.

## Consequences
The deployer cannot edit its own policy, but it can perform broad EC2 actions in the region and S3 actions on matching bucket names. Narrow these permissions before using the setup for production workloads.
