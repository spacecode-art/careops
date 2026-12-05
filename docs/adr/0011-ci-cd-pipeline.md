# ADR 0011: Build once in CI, deploy the image from S3 over SSM

Status: accepted

## Context
Until now Ansible copied the source to the server and built the image there. That is slow, not reproducible, and the server needs build tooling and network access to package indexes.

## Decision
- GitHub Actions runs tests, a migration check, an image build and a Trivy scan on every pull request. Only workflow runs on `main` can deploy; they start on a push or manual dispatch.
- The image is saved as a tarball and uploaded to S3 under releases/<commit sha>/ with a checksum and the compose file.
- The deploy job assumes the OIDC role (ADR 0010) and sends one SSM command, which runs /usr/local/bin/careops-deploy on the server.
- The script checks the sha format and checksum, loads the image, starts compose with --no-build, waits for /health/ready/ and rolls back to the previous image if it fails.
- Ansible only prepares the host: Docker, Nginx, TLS, the env file, the AWS CLI and the deploy script.

## Why
Building once in CI means the server gets the same image that passed the tests and security scan, instead of rebuilding from source on the host. S3 reuses the artifact bucket already in the project and lets the server download releases with its limited instance role, without adding a container registry. The scan blocks releases with known high or critical issues that have fixes available. Only `main` can deploy, so changes must be merged before they can reach the server.

## Consequences
- Rollback restores the old image but not the database. Migrations are not reversed, so they must stay backward compatible.
- The checksum catches accidental corruption, not tampering. The CI role is scoped to writing releases, but the deployer role still has broader S3 access (ADR 0002).
- A fresh server needs a pipeline run after Ansible to get the app.
- Trivy with ignore-unfixed can still fail the build when a base image gets a new fixable CVE. That is intended.
- Actions are pinned to version tags, not commit SHAs. SHA pinning is future work.
- The runtime image runs an OS package upgrade at build time to clear fixable CVEs that Trivy flagged. Builds pick up security patches, but they are not byte-for-byte reproducible. Pinning the base image by digest and updating it deliberately is the stricter option.
