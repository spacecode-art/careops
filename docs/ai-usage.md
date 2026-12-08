# AI usage

I used Claude (Anthropic) to speed up implementation and troubleshoot issues. I set the project direction and architecture, reviewed suggestions, made the final decisions, and ran the checks recorded below.

## How the work ran
I defined the project brief and architecture, then worked task by task on separate branches. Claude helped accelerate implementation; I reviewed and integrated the changes, ran checks, and recorded the results.

## Per task

### Planning
- Led by me: defined the project scope and architecture across the app, containers, infrastructure, CI/CD, and monitoring.
- My decisions: AWS, Django + PostgreSQL, the CareOps idea, and the region.

### Task 1
- Used for: Django scaffold and environment-based settings; models, admin and model tests; public views, templates, appointment form, seed command and view tests; the AWS deployer role and policy; health endpoints, metrics wiring and their tests.
- Wrong or incomplete: the first Git flow I was given committed straight to `main` with no remote. I rejected it and required one branch per feature with pull requests.
- Checked by me: From the repository root, ran the following commands; migrations, checks, tests, and demo-data seeding succeeded:

  ```text
  cd app
  python manage.py makemigrations core
  python manage.py migrate
  python manage.py check
  python manage.py test
  python manage.py createsuperuser  # local only
  python manage.py seed_demo
  python manage.py runserver
  ```

  Opened `/admin/` and manually added a facility with a department, a service, and an appointment. I also checked the health and monitoring endpoints locally: both liveness and readiness returned HTTP 200 while PostgreSQL was running. After stopping the database container, readiness returned HTTP 503 with the database check marked as failed, while liveness still returned HTTP 200. I started the database container again and fetched `/metrics`; the response included Prometheus Python runtime and process metrics.

### Task 2
- Used for: drafting the Dockerfile and Compose setup, comparing worker and container security options, and creating the README architecture diagram in Mermaid syntax.
- Checked by me: From `app/`, I ran these commands to validate and start the Compose stack, inspect its security settings, and check health and metrics:

  ```sh
  docker compose config -q && echo "compose file ok"
  docker compose up -d --build
  docker compose ps
  docker compose logs migrate | tail -5
  curl -i localhost:8000/health/ready/
  docker compose exec web python manage.py seed_demo
  docker compose exec web python manage.py createsuperuser
  docker compose exec web id
  docker compose exec web ls -a /app
  docker compose exec web touch /app/x
  docker images careops-web
  docker compose stop db && curl -i localhost:8000/health/ready/; curl -i localhost:8000/health/live/
  docker compose start db
  curl -s localhost:8000/metrics | grep -c django_http
  docker compose down
  ```

  The web container ran as `uid=10001(app)`, and `/app` contained the application files but no `.env` file. The write attempt failed because the filesystem is read-only. Docker reported the `careops-web:local` image at 189 MB. When I stopped PostgreSQL, readiness returned HTTP 503 with the database check marked as failed, while liveness stayed at HTTP 200. After restarting PostgreSQL, the metrics check counted 442 Django HTTP metric series. `docker compose down` removed the containers and network while retaining the database volume because I did not pass `-v`.

### Task 3 / Task 5
- Used for: drafting the Terraform and cloud-init baseline, plus Ansible setup for Docker, Nginx/TLS, and app deployment.
- Checked by me: I ran these checks against the provisioned host and domain:

  ```sh
  dig +short careops.tawira.co.ke
  curl -i http://careops.tawira.co.ke/
  terraform output
  # On the EC2 host over SSH:
  whoami
  sudo cloud-init status --wait
  sudo ufw status verbose
  sudo sshd -T | grep -E 'passwordauthentication|permitrootlogin'
  # From my local machine:
  nc -vz -w3 108.132.135.151 8000
  ```

  DNS resolved to the EC2 public address, and the domain returned HTTP 200 from Nginx. The page was the static host landing page created by cloud-init, so this verifies the host and Nginx baseline, not deployment of the Django app. I connected as `ubuntu`; cloud-init reported `done`; UFW was active with incoming traffic denied by default, SSH rate-limited, and ports 80 and 443 allowed. `sshd -T` showed password authentication and root login are disabled. My external connection check to port 8000 timed out, so the app port was not reachable from my client. Terraform output provided the instance's public IP and SSH command.

### Ansible deployment
- Used for: drafting the Docker, Nginx, and app roles, including TLS setup and the two-pass Nginx template.
- Problems found and corrected: Ansible initially did not load the secrets variables; check mode did not exercise the full deployment; `$` in the Django key needed escaping for Compose; and Certbot and Ansible both tried to manage the Nginx site file. Ansible now owns the site configuration, and Certbot uses `certonly` to issue certificates.
- Checked by me: `ansible-playbook site.yml` completed with `ok=21 changed=2 failed=0`; the app readiness task succeeded. I checked the live endpoints: HTTP redirected to HTTPS (301), the HTTPS home page returned HTTP/2 200, `/metrics` returned 404 from Nginx, and `/health/ready/` reported the database as `ok`.

### Task 4
- Used for: Claude helped draft the Terraform bucket configuration and AWS CLI syntax for checking access, encryption, object hashes, and presigned URLs.
- Checked by me: uploaded and downloaded artifact hashes matched; all four S3 Block Public Access settings were enabled; `head-object` showed `AES256` encryption; a direct unauthenticated object request returned 403; and a presigned URL returned 200 before its 20-second expiry, then 403 after waiting 25 seconds.
- Issue encountered: Terraform reported that a saved plan was stale after the state changed. I discarded the old plan and generated a fresh one before continuing.

### Task 6: AWS access and CI/CD
- Used for: Claude helped draft the IAM and Terraform configuration, workflow, and deploy script. I reviewed and adjusted them as I built the pipeline.
- Decisions I made: use OIDC instead of long-lived AWS keys; build the image once and deploy that same image; limit deployment to `main`; keep deployer-policy changes with my admin user. Claude suggested SSM Run Command instead of SSH from the GitHub runner, and I accepted it after checking the role and its permissions.
- Problems I worked through: early IAM checks showed that the deployer could not change its own policy and did not have the SSM read access I needed. I used my default AWS user for policy changes, reran the SSM check after `apply`, and corrected an SSH attempt that targeted my own IP. The first Trivy action reference failed to resolve, so I checked the upstream repository and pinned a commit SHA. Trivy also reported fixable high-severity OS package findings; I added an OS package upgrade to the runtime image. The first deploy was rejected by the OIDC trust check. I compared the CloudTrail event with the repository IDs from GitHub, corrected the Terraform repository value, and applied the change.
- Checked by me: `terraform apply tfplan` reported 7 added, 1 changed, and 0 destroyed; the instance ID stayed the same and SSM reported `Online`. I set the `AWS_ROLE_ARN` secret and `INSTANCE_ID` and `ARTIFACTS_BUCKET` variables, and GitHub listed them. The pull request test and build jobs passed; after the trust fix, deployment passed, `/health/ready/` returned `ok`, and `/opt/careops/.current` contained the merge commit SHA.
- One thing I can explain: the OIDC subject condition restricts the CI role to this repository's `main` branch, so pull requests and other branches cannot deploy.

  ```sh
  cd infra/terraform
  gh secret set AWS_ROLE_ARN --body "$(terraform output -raw ci_role_arn)"
  gh variable set INSTANCE_ID --body "$(terraform output -raw instance_id)"
  gh variable set ARTIFACTS_BUCKET --body "$(terraform output -raw artifacts_bucket)"
  gh secret list && gh variable list
  ```

### Task 7: Monitoring and incident response
- I set up the monitoring stack and alerts. I used AI to help with first drafts of the Compose file, rules, dashboard, and Alertmanager config, then deployed and corrected them.
- The dashboard first failed to load because `dashboards.yml` was empty; I found that with `ls -la` and `wc -c`. The inhibit rule was missing on the server, so one test sent three emails. I found it with `grep` and deployed the rule.
- In the 6 Dec EAT stop test, the app stopped at 13:19:57. Emails arrived for `AppDown` at 13:21, `NotReady` at 13:22, and `SiteUnreachable` at 13:23; Gmail shows only the minute. I restored the app at 13:36:44 (16m 47s downtime). The `NotReady` resolved email arrived at 13:37; I did not check the other two. An earlier stop at 23:35 EAT on 5 Dec (20:35 UTC) ended before any alert fired.
- In the database-only test I stopped `careops-db-1` at 14:44:49 EAT and left the app running. `AppDown` stayed green. `NotReady`, `SiteUnreachable` and `HighErrorRate` emailed at 14:47, 14:48 and 14:51. I restored the database at 14:53:45, and the resolved emails arrived at 14:57, 14:58 and 15:01. The AI had told me `SiteUnreachable` would stay green and it was wrong: the home page needs the database, so the public probe failed too. I caught it on the Prometheus alerts page and confirmed it in the app logs, which show the home page returning 500 to the blackbox exporter two seconds after the stop.
- I wrote the runbook, including its wording, tests, timings and decisions. Claude only polished the wording.

### Bonus: KVM
- AI use for this task: I used Claude to guide the KVM setup: it gave me the commands and helped me troubleshoot when the VM failed to boot because my image download was truncated. I ran every command myself, verified the image checksum, and collected the evidence from my own machine.
- See the [KVM task notes](kvm.md).
