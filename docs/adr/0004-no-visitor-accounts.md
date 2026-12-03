# ADR 0004: No visitor accounts

Status: accepted

## Context
Visitors could register and log in to see their own appointment requests.

## Decision
Requests stay anonymous. Only staff have accounts, through Django Admin.

## Why
Accounts add password reset, ownership checks and brute-force protection, which is a lot of surface for a part of the project that is not the focus. A "my appointments" page also moves toward patient-data workflows that the scope excludes. Abuse of the public form is handled with throttling in Django and rate limiting at Nginx instead.

## Consequences
Visitors cannot look their requests up again. If accounts are added later, Appointment gets a nullable user foreign key and the views get ownership tests.