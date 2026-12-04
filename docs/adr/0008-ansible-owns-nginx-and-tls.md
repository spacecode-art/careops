# ADR 0008: Ansible owns Nginx configuration and Certbot issues certificates

Status: accepted

## Context

Both Ansible and Certbot's Nginx installer could rewrite the same site file. That made the deployed configuration harder to predict and repeat safely.

## Decision

Ansible owns the Nginx configuration and Certbot only issues certificates with `certonly`.

## Why

Keeping one tool responsible for the site file makes its contents reviewable and repeatable. The first Ansible template serves HTTP so the ACME challenge can complete; after a certificate exists, Ansible writes the final TLS configuration. The site explicitly allows TLS 1.2 and 1.3, avoiding the older TLS protocols. Certbot's installer-managed options file is not part of this configuration.

## Consequences

Certificate renewal updates certificate files in place. Nginx must reload to use renewed certificates; renewal should be checked with Certbot's dry-run mode.
