# Runbook

Use SSH or SSM to reach the EC2 host. App commands run from `/opt/careops`. Grafana and Prometheus are available through an SSH tunnel; see ADR 0012.

## AppDown

- **Meaning:** Prometheus cannot scrape the app for 1 minute.
- **Check:** Inspect the app, migration job, and logs on the host:

  ```sh
  cd /opt/careops
  sudo docker compose ps
  sudo docker compose logs --tail=100 web migrate
  curl -fsS http://127.0.0.1:8000/metrics >/dev/null
  ```

- **Likely causes:** Stopped container, failed deploy or migration, or low host resources.
- **Fix:** If the container is stopped, start it again with `sudo docker start careops-web-1`. That is what I did in the stop test. If it is crashing or a deploy failed, follow the error in the logs and check the SSM output and `/opt/careops/.current`. A deploy that fails readiness rolls back automatically. For a manual rollback, run `sudo /usr/local/bin/careops-deploy FULL_COMMIT_SHA` with a known-good 40-character SHA.
- **Confirm:** `/metrics` responds, `https://careops.tawira.co.ke/health/ready/` returns ok, and the alert clears.
- **Escalate if:** The app keeps restarting, the cause is unclear, or recovery could affect the database.

**Stop test (EAT, 6 Dec 2026):** I stopped the app at 13:19:57. The `AppDown` email arrived at 13:21, about 1 to 1.5 minutes later (Gmail shows only the minute). The app came back at 13:36:44, after 16m 47s. `NotReady` and `SiteUnreachable` emails also arrived, at 13:22 and 13:23, because the inhibit rule was missing on the server. It is deployed now, so a repeat test should send only `AppDown`. An earlier stop at 23:35 EAT on 5 Dec ended before the alert wait periods, so no alerts fired.

## NotReady

- **Meaning:** `/health/ready/` has failed for 2 minutes. It checks the database and returns 503 if the database cannot answer.
- **Check:** On the host, run:

  ```sh
  curl -i http://127.0.0.1:8000/health/ready/
  cd /opt/careops
  sudo docker compose ps
  sudo docker compose logs --tail=100 db
  sudo docker compose exec db pg_isready -U careops -d careops
  ```

- **Likely causes (the first one I have seen):** PostgreSQL is down or restarting, the disk is full, or the app cannot connect to the database.
- **Fix:** Restore PostgreSQL or correct its configuration, for example `sudo docker start careops-db-1`. Do not delete the database volume.
- **Confirm:** Readiness returns HTTP 200 with `"database": "ok"` and the alert clears.
- **Escalate if:** PostgreSQL will not start, data may be damaged, or the fix could affect stored data.

**What I saw in the app stop test:** `NotReady` also fired, and the email arrived at 13:22 EAT, about 2 minutes after the app stopped. The resolved email for `NotReady` arrived at 13:37, within about a minute of the restart. I did not check the other two.

**Database-only test (EAT, 6 Dec 2026):** I stopped `careops-db-1` at 14:44:49 and left the app running. `curl` on the public `/health/ready/` returned 503. `NotReady` emailed at 14:47, about 2 minutes later. `SiteUnreachable` emailed at 14:48 and `HighErrorRate` at 14:51. `AppDown` stayed green the whole time, because the app still answered its metrics scrape. So a database outage looks different from an app outage: readiness fails, and the home page returns errors because it reads from the database, which is also why the other two fired. The inhibit rule did nothing here, which is correct, because it only applies when `AppDown` fires. I started the database again at 14:53:45, which is 8m 56s after the stop. `/health/ready/` returned ok straight away, and the app reconnected without a restart. The resolved emails arrived at 14:57 for `NotReady`, 14:58 for `SiteUnreachable` and 15:01 for `HighErrorRate`. `HighErrorRate` was last because it looks back over a 5-minute window of past errors.

## SiteUnreachable

- **Meaning:** The public HTTPS check has failed for 3 minutes.
- **Check:** From outside the server, run `curl -Iv https://careops.tawira.co.ke/` and `dig +short careops.tawira.co.ke`. On the host, run `sudo systemctl status nginx`, `sudo nginx -t`, and `sudo certbot certificates`.
- **Likely causes:** Nginx is down or misconfigured, DNS points to the wrong address, TLS has expired, or the app behind Nginx is down (Nginx then returns 502).
- **Fix:** Correct DNS, Nginx, or the certificate. If the app is down, start it as described under `appdown`.
- **Confirm:** The public URL returns HTTP 200 over HTTPS and the probe succeeds.
- **Escalate if:** DNS or the cloud network is outside your control, or the site stays down after these checks.

**Seen:** It fired at 13:23 EAT during the app stop test, because Nginx could not reach the stopped app. It also fired at 14:48 EAT during the database-only test, because the home page needs the database and returned errors, so this alert does not always mean Nginx or DNS is the problem.

## HighErrorRate

- **Meaning:** More than 5% of responses are HTTP 5xx for 5 minutes, with enough traffic to measure the rate.
- **Check:** Review response codes in Grafana. On the host, run:

  ```sh
  cd /opt/careops
  sudo docker compose logs --tail=200 web
  cat .current
  ```

- **Likely causes:** A bad release, app error, or database problem.
- **Fix:** Address the error in the logs. If it started with a release, run `sudo /usr/local/bin/careops-deploy FULL_COMMIT_SHA` with a known-good 40-character SHA.
- **Confirm:** The 5xx rate drops and the alert clears.
- **Escalate if:** Errors continue after rollback or suggest data loss or a security issue.

**Seen:** It fired at 14:51 EAT during the database-only test, about 6 minutes after the database stopped, because the home page returned 5xx responses. Scanner traffic produces many 404s, which are client errors and do not count here.

## HighLatency

- **Meaning:** The app's 95th percentile response time is over 1 second for 10 minutes.
- **Check:** Review latency and host panels in Grafana. On the host, run `free -h`, `df -h /`, and `sudo docker compose ps`; check app and database logs.
- **Likely causes:** Host pressure, slow database work, increased traffic, or a recent release.
- **Fix:** Address the resource or query problem, or redeploy a known-good release if the issue began after a deploy.
- **Confirm:** Latency falls below 1 second and the alert clears.
- **Escalate if:** Latency stays high without a clear cause or memory or disk is nearly exhausted.

Not tested. Normal p95 on the dashboard is about 20 ms.

## DiskAlmostFull

- **Meaning:** Less than 15% of the root disk has been free for 10 minutes.
- **Check:** Run `df -h /`, `sudo docker system df`, `sudo journalctl --disk-usage`, and `sudo du -xhd1 /var /opt 2>/dev/null`.
- **Likely causes:** Container images, logs, app files, or other data have grown.
- **Fix:** Find what uses the space before deleting anything. Keep the database volume and current and rollback images. Remove only files known to be safe, or expand the disk through the infrastructure process.
- **Confirm:** Root free space is above 15% and the alert clears.
- **Escalate if:** You cannot safely free space or the database volume is affected.

Not tested.

## MemoryLow

- **Meaning:** Available memory is below 10% for 10 minutes.
- **Check:** Run `free -h`, `sudo docker stats --no-stream`, `ps aux --sort=-%mem | head`, and `sudo journalctl -k -n 80`.
- **Likely causes:** A process is using too much memory, traffic has increased, or the host lacks memory.
- **Fix:** Find and address the process using the memory. Restart a service only if needed.
- **Confirm:** Available memory rises above 10% and the alert clears.
- **Escalate if:** Services are being killed or the problem keeps returning.

Not tested. Memory use on the dashboard sits around 40%.

## CertificateExpiringSoon

- **Meaning:** The public TLS certificate expires in under 14 days, and the condition lasts 1 hour.
- **Check:** Run `sudo certbot certificates`, `sudo certbot renew --dry-run`, and `sudo systemctl list-timers | grep -i certbot`. Check DNS and public access to ports 80 and 443.
- **Likely causes:** Renewal failed, DNS changed, or the HTTP challenge cannot reach Nginx.
- **Fix:** Correct DNS or HTTP access, then renew with Certbot. The renewal config uses the nginx installer, so Nginx reloads by itself after a successful renewal.
- **Confirm:** The certificate has a new expiry date and the probe clears.
- **Escalate if:** Renewal fails and the certificate is within 7 days of expiry.

Not tested. The dashboard showed about 13 weeks left on 6 Dec 2026.

## Post-incident notes: 6 Dec 2026 alert test

- **What happened:** I stopped the app container on purpose to test alerting. `AppDown`, `NotReady` and `SiteUnreachable` fired and each sent an email.
- **Timeline (EAT):** 13:19:57 app stopped. 13:21 `AppDown` email. 13:22 `NotReady` email. 13:23 `SiteUnreachable` email. 13:36:44 app started again. 13:37 `NotReady` resolved email.
- **Cause:** A deliberate stop. The test also showed a real fault: the inhibit rule was in the repo but not on the server, so I got three emails instead of one.
- **Fix:** I started the container again. I then added the missing `inhibit_rules` block to the Alertmanager template, redeployed with Ansible, and confirmed in the Alertmanager logs that it loaded the new config.
- **What changes so it does not repeat:** After a deploy I check the config on the server as well as in the repo. A repeat test should send only `AppDown`.

## Post-incident template

Copy this block for each real incident and fill it in within a few days of the fix.

- **What happened:**
- **Timeline (EAT):**
- **Cause:**
- **Fix:**
- **What changes so it does not repeat:**
