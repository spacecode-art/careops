# CareOps

A small healthcare facility directory built with Django and PostgreSQL. Visitors browse facilities and services and send appointment requests. Staff manage everything through Django Admin.

The app is deliberately small. This repo is my DevOps assessment for Savannah Informatics, so most of the effort goes into containers, AWS, automation, CI/CD and monitoring rather than features. All data is synthetic. There are no real patient records.

## How the assessment maps to this repo

| Task | What | Where |
|---|---|---|
| 1 | Version control, web app + database | `app/`, git history |
| 2 | Docker | `docker/`, `docker-compose.yml` |
| 3 | EC2, SSH, static IP, Nginx, cloud-init | `infra/terraform/`, `infra/ansible/` |
| 4 | S3 storage and access control | `infra/terraform/storage.tf` |
| 5 | Infrastructure as code (Terraform) | `infra/terraform/` |
| 6 | CI/CD with GitHub Actions | `.github/workflows/` |
| 7 | Monitoring, alerts, incident response | `monitoring/`, `infra/ansible/roles/monitoring/`, `docs/runbook.md` |
| Bonus | KVM virtual machine | `docs/kvm.md`, `docs/kvm-evidence/` |

## Stack

Django 5.2, Django REST Framework, PostgreSQL, Gunicorn, Nginx, Docker, AWS (eu-west-1), Terraform, Ansible, and GitHub Actions. Prometheus, Grafana, Node Exporter, Blackbox Exporter, and Alertmanager monitor the app and host.

## Run it locally

Needs Python 3.11+ and Docker (for Postgres).

    git clone https://github.com/spacecode-art/careops.git && cd careops
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r app/requirements.txt
    cp .env.example .env        # then put a real DJANGO_SECRET_KEY in it
    docker run -d --name careops-db -p 127.0.0.1:5432:5432 \
      -e POSTGRES_USER=careops -e POSTGRES_PASSWORD=careops -e POSTGRES_DB=careops \
      postgres:16-alpine
    cd app && python manage.py migrate && python manage.py runserver

Or from the repository root with Docker Compose, which starts the app and PostgreSQL and runs migrations before the app starts:

    cp .env.example .env    # set a real DJANGO_SECRET_KEY
    docker compose up -d --build
    docker compose exec web python manage.py seed_demo

## Deploy to the server

Terraform creates the host and its networking. Ansible prepares the host, and GitHub Actions deploys the app. Set the required Terraform values, apply the infrastructure, and point the domain's A record to the resulting Elastic IP:

Prerequisite: run `infra/iam/bootstrap-deployer.sh YOUR_IAM_USERNAME` once with your administrator's default AWS CLI profile, replacing the placeholder with your IAM user name. Configure Terraform's `careops` AWS profile to assume the resulting deployer role.

    cd infra/terraform
    cp terraform.tfvars.example terraform.tfvars   # set admin_cidr, ssh_public_key, and github_repo
    terraform init && terraform apply
    # point the DNS A record at the public IP from terraform output
    cd ../ansible
    cp inventory.ini.example inventory.ini         # set the host IP
    ansible-galaxy collection install -r requirements.yml
    cp group_vars/all/secrets.yml.example group_vars/all/secrets.yml
    # Set django_secret_key, postgres_password, grafana_admin_password,
    # alert_email, alert_smtp_password, and certbot_email in secrets.yml
    ansible-playbook site.yml

Before deploying, set Ansible's `artifacts_bucket` to the bucket name from `terraform output`. Add the CI role ARN as the `AWS_ROLE_ARN` GitHub Actions secret, and set `INSTANCE_ID` and `ARTIFACTS_BUCKET` as repository variables. After Ansible prepares the host, merge a pull request into `main` to trigger deployment, or run `ci-cd` manually from the Actions tab on `main`.

The app is served at <https://careops.tawira.co.ke>. Run `terraform destroy` when the host is not needed; a later apply may assign a different Elastic IP, so update DNS if it changes.


## Architecture

The diagram shows the components currently deployed.

```mermaid
flowchart LR
    visitor["Visitor"]
    dev["Developer"]

    subgraph github["GitHub"]
        repo["Repository"]
        ci["Actions pipeline<br/>test, build, scan, deploy"]
    end

    subgraph aws["AWS eu-west-1, provisioned by Terraform"]
        s3[("S3<br/>release artifacts")]
        subgraph vpc["VPC, public subnet, security group"]
            subgraph ec2["EC2 Ubuntu, Elastic IP, configured by Ansible"]
                nginx["Nginx<br/>TLS and rate limiting"]
                web["web container<br/>Gunicorn and Django :8000"]
                db[("PostgreSQL container")]
                prom["Prometheus"]
                graf["Grafana"]
                nodeexp["Node Exporter"]
                blackbox["Blackbox Exporter"]
                alertmanager["Alertmanager"]
            end
        end
    end

    dev -->|"push, pull request"| repo
    repo --> ci
    ci -->|"OIDC role"| s3
    ci -->|"SSM Run Command"| ec2
    ec2 -.->|"pull artifact"| s3
    visitor -->|"HTTPS"| nginx
    nginx -->|"127.0.0.1:8000"| web
    web --> db
    prom -->|"scrape /metrics"| web
    prom -->|"scrape host metrics"| nodeexp
    prom -->|"probe readiness and public site"| blackbox
    prom -->|"send alerts"| alertmanager
    graf --> prom

    classDef built fill:#ccfbf1,stroke:#0f766e,color:#134e4a
    class web,db,repo,nginx,visitor,dev,s3,ci,prom,graf,nodeexp,blackbox,alertmanager built
```

Nginx reaches the app through `127.0.0.1:8000`; the database is not published to the host. Nginx returns 404 for public `/metrics` requests. Monitoring services listen on localhost; reach Grafana, Prometheus, and Alertmanager through an SSH tunnel (ADR 0012).

## How I work in this repo

- `main` is protected. Every change goes through a short-lived branch and a pull request.
- Commit messages follow `type(scope): summary` (feat, fix, chore, build, ci, docs, test).
- Config comes from environment variables. Nothing secret is committed. `.env.example` has placeholders only.
- Decisions are written down as short ADRs in `docs/adr/`.

## Docs

- `docs/adr/` architecture decision records (0001 region, 0002 deployer role, 0003 server-rendered UI, 0004 no visitor accounts, 0005 health checks, 0006 container design, 0007 infrastructure baseline, 0008 Ansible and TLS, 0009 artifact bucket, 0010 CI identity and SSM deploy channel, 0011 CI/CD pipeline, 0012 monitoring)
- `docs/ai-usage.md` where and how I used AI, per task
- `docs/ai-reflection.md` answers to the AI reflection questions
- `docs/tasks.md` approach and challenges, per task
- `docs/timeline.md` time actually spent
- `docs/kvm.md` KVM setup, evidence and challenges; links to its AI-use and time entries
- `docs/runbook.md` incident response

## Before running Terraform

GitHub puts the numeric owner and repository IDs in the OIDC token, so `github_repo` in `terraform.tfvars` has to use them. Get yours with:

    gh api repos/<owner>/careops --jq '"\(.owner.login)@\(.owner.id)/\(.name)@\(.id)"'

The deployer role is created once by an admin user with `infra/iam/bootstrap-deployer.sh`.
