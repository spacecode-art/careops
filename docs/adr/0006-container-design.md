# ADR 0006: Container design

Status: accepted

## Context
The app has to run the same way on my laptop, in CI and on the EC2 instance.

## Decision
- One image, built in two stages. The builder makes a virtualenv; the final image copies only that venv and the code.
- Runs as a non-root user (uid 10001).
- Gunicorn with one worker and four threads.
- Static files collected at build time and served by Whitenoise.
- Migrations run as a separate one-shot compose service, not on app start.
- The database is not published to the host. The web port is bound to 127.0.0.1 only.
- Nginx runs on the host (Task 3), not in compose, and proxies to 127.0.0.1:8000.

## Why
- Two stages keep pip and its caches out of the runtime image.
- Non-root, no capabilities and a read-only filesystem limit what a compromised process can do.
- One worker means /metrics counters and the throttle counters live in a single process, so they are accurate (see ADR 0005 and ADR 0004). Threads still give some concurrency for a small site.
- A separate migrate step means scaling or restarting web never races on schema changes.
- Nginx on the host is what Task 3 asks for, and it keeps TLS and rate limiting in one place.

## Consequences
Concurrency is limited. If traffic grows I would move to several containers behind a shared cache (Redis) for throttling and use Prometheus multiprocess mode. The image uses a tag, not a digest, so base image updates are picked up on rebuild.