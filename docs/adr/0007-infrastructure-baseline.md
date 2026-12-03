# ADR 0007: Terraform for the network and server, cloud-init for the baseline

Status: accepted

## Context
Tasks 3 and 5 both need a VM, networking and firewall rules. Building the VM by hand and again in Terraform would be duplicate work.

## Decision
- Terraform creates a VPC, one public subnet, internet gateway, security group, key pair, EC2 instance and Elastic IP.
- cloud-init only does the OS baseline: Nginx with a landing page, ufw, SSH hardening, automatic security updates.
- Ansible (next branch) installs Docker, configures Nginx and TLS, and deploys the app.
- Instance type t3.small, Ubuntu 24.04, 20 GB encrypted gp3, IMDSv2 required.
- SSH is allowed from one /32 address. Ports 80 and 443 are open to the world. Nothing else is open.
- Terraform state is local and gitignored for now.

## Why
- One public subnet is enough for this single-server assessment: the host needs inbound web access and outbound access for updates and image pulls. Adding private subnets and a NAT gateway would add cost and setup without improving this small demo in a meaningful way.
- SSH is restricted to my current public IP (`/32`) to keep administrative access narrow. If my IP changes, I will update `admin_cidr` and apply Terraform again.
- cloud-init establishes the machine's first-boot baseline: packages, firewall rules, SSH hardening and a simple Nginx page. Ansible handles the application-specific setup and deployment so infrastructure bootstrapping stays separate from repeatable configuration work.
- `t3.small` is a modest choice for running the demo stack on one host while keeping the instance cost down. It is sized for the assessment workload, not for production traffic; I would review capacity before using it for a real service.

## Consequences
- Local state means only one person can apply, and losing it means losing track of resources. A remote S3 backend with locking would fix this.
- A single instance in a single zone is a single point of failure.
- If my home IP changes I must update admin_cidr and re-apply.
