# ADR 0003: Server-rendered templates with vendored Bootstrap

Status: accepted

## Context
The brief asks for a polished public site, but the assessment is about DevOps.

## Decision
Django templates, Bootstrap 5.3.3 copied into `app/static/vendor/`, one small JS file. No frontend framework, no CDN.

## Why
One container serves everything, so there is no second build or deployment. No third-party host at runtime means no extra outbound dependency and an easy future Content-Security-Policy.

## Consequences
Bootstrap upgrades are manual. Static files are served by Whitenoise inside the container.