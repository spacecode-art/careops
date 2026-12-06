# ADR 0012: Host-local monitoring and email alerts

Status: accepted

## Context

The app and host need basic monitoring, but monitoring endpoints should not be exposed to the public internet. Email should alert me when the app or host has a problem.

## Decision

- Prometheus scrapes the app and host metrics. Blackbox Exporter checks readiness and the public HTTPS site. Grafana shows the metrics and is reached through an SSH tunnel.
- Alertmanager sends email through Gmail SMTP. Ansible writes the SMTP password to a separate file readable only by the Alertmanager container user; the password is not stored in the Alertmanager config.
- When `AppDown` fires, an inhibit rule suppresses `NotReady` and `SiteUnreachable` notifications so one app outage sends one email instead of three.
- All monitoring services run on the CareOps server and listen on localhost. A full server outage therefore prevents email alerts; an external uptime check would cover that case.

## Why

This gives me useful app and host health information without opening monitoring ports to the internet. Keeping the SMTP password in a separate file limits where it appears. The inhibit rule reduces duplicate messages when one app outage also causes readiness and public-site checks to fail. The tradeoff is that monitoring on the same server cannot report that server going offline.

## Consequences

- Prometheus, Grafana, and Alertmanager are available through an SSH tunnel from an authorized machine.
- Email delivery depends on Gmail SMTP and the credentials configured by Ansible.
- A separate external uptime check is still needed to detect a complete host or network outage.
- The monitoring containers use host networking so they can scrape the app on 127.0.0.1:8000. Isolation comes from loopback-only listeners, dropped capabilities, no-new-privileges and the closed security group, not from Docker networking.
- One database outage sends several emails (`NotReady`, `SiteUnreachable` and `HighErrorRate`), because the inhibit rule only covers an app outage. I saw this in the database-only test.
- The Prometheus config and rules, and the Grafana files, are checked in CI. The data source and dashboard are provisioned from files, so a rebuilt server gets the same setup.
- Prometheus keeps 15 days or 4 GB of data on the same 20 GB disk. The monitoring images are pinned by tag and not scanned by Trivy yet.
- Tested on 6 December 2026 by stopping the app, and separately by stopping only the database. The times are in the runbook.
