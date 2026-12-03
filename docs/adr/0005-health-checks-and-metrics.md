# ADR 0005: Separate liveness and readiness, metrics behind the proxy

Status: accepted

## Context
Docker, deployment checks and Prometheus all need to know whether the app is healthy. They ask different questions.

## Decision
- `/health/live/` only proves the process answers. No dependencies.
- `/health/ready/` runs `SELECT 1` and returns 503 if the database fails. The error goes to the log, not the response.
- `/metrics` comes from django-prometheus. Nginx will not forward it to the internet; Prometheus scrapes it from inside the host.

## Why
If liveness checked the database, a database outage would make the orchestrator restart healthy app containers, which does not fix anything. Readiness is the one that should fail when the database does. Metrics expose paths, status codes and timings, which is useful to an attacker, so they stay internal.

## Consequences
Gunicorn runs several workers and each keeps its own counters, so a scrape hits one worker at random. I will either run a single worker with threads, or enable Prometheus multiprocess mode. Decision recorded in the Docker ADR.