# ADR 0001: Use AWS in eu-west-1

Status: accepted

## Context
The assessment allows AWS, Azure or GCP. I have an AWS account and the CLI configured.

## Decision
AWS, region eu-west-1 (Ireland).

## Why
It is the closest region to Nairobi that is enabled by default with full service coverage. af-south-1 is nearer but needs opt-in and has fewer services.

## Consequences
Latency from Kenya is higher than a local region would be. Fine for a demo.