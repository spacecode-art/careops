# AI reflection
## 1. What did you use AI for across the tasks?

- **Task 1:** Django app, tests, health checks and metrics.
- **Task 2:** Dockerfile and Docker Compose.
- **Task 3:** The cloud-init baseline, and the Ansible roles for Docker, Nginx, TLS and the app.
- **Task 4:** The S3 bucket in Terraform and the AWS CLI checks.
- **Task 5:** Terraform for the VPC, subnet, security group, EC2 instance and Elastic IP.
- **Task 6:** IAM, OIDC, GitHub Actions and the deploy script.
- **Task 7:** Monitoring drafts; Claude only polished the runbook wording I wrote. The tests and timings were mine.
- **Across all tasks:** The README architecture diagram, ADR drafts and documentation tidying.

More detail is in the [AI usage notes](ai-usage.md).

## 2. Which tools or workflow framework did you use?

Claude. No Superpowers, GSD, Spec Kit, OpenSpec or BMAD. I wrote the brief, then used one branch and PR per feature, with squash merges. Claude suggested file contents, templates and commands, and I ran and checked them myself.

## 3. One AI suggestion that improved the work

I had decided to use OIDC instead of stored AWS keys. I asked Claude how GitHub Actions could deploy to the server without opening SSH to GitHub's changing IP addresses. It suggested SSM Run Command, so the pipeline needs no SSH access and port 22 stays closed. I checked the role's permissions and confirmed the pipeline could deploy.

## 4. One time AI was wrong

The OIDC trust policy used the `owner/name` subject format. The deploy failed with “not authorized.” I checked CloudTrail, saw the numeric owner and repo IDs in the subject AWS received, confirmed them with the GitHub API and fixed the policy.

## 5. Two decisions I made without AI

**CareOps on Django.** I came up with the CareOps idea and wrote the project brief myself. I chose Django because Savannah uses it heavily, so the project matches the stack I would be maintaining.

**A subdomain of a domain I own.** I used `careops.tawira.co.ke` so I could get a real TLS certificate and serve the site over HTTPS. My main domain was already used by another site, so a subdomain left it untouched.

## 6. One part I would struggle to defend

The IAM policy details, especially `PassRole` and the name-prefix conditions. I know what they are meant to restrict, but I would need to walk through what each statement allows and blocks before changing them. infra/iam/deployer-policy.json and infra/terraform/iam.tf.
