# ADR 0009: Private S3 bucket for release artifacts

Status: accepted

## Context
Task 4 needs cloud storage with access control. Task 6 needs somewhere for the pipeline to put build artifacts and for the server to pull them from.

## Decision
- One bucket, created in Terraform: careops-artifacts-<random>.
- All four Block Public Access settings on, ACLs disabled (BucketOwnerEnforced).
- Versioning on, old versions expire after 30 days.
- Default encryption with SSE-S3.
- Bucket policy denies any request that is not over TLS.
- Access is through IAM only. Sharing a single object is done with a short-lived presigned URL.
- Terraform state stays local for now.

## Why
The bucket holds release artifacts, so public access would expose files that should only be available to authorized pipeline and server roles. Blocking public access at the bucket level makes private access the default and reduces the chance of an accidental public release. Versioning preserves earlier artifact copies so an overwrite or bad upload can be recovered. Disabling ACLs keeps permissions in one place: IAM and the bucket policy, instead of adding a second, per-object permission system that is easier to misconfigure.

## Consequences
- SSE-S3 is not KMS, so there is no key-level audit trail. Fine for non-secret build output.
- No access logging yet.
- In Task 6 the pipeline gets a role that can only write under releases/, and the EC2 instance gets a role that can only read it. The deployer role's s3:* on careops-* is broader than that and should be narrowed.
- Remote Terraform state in S3 with locking is the next improvement.
