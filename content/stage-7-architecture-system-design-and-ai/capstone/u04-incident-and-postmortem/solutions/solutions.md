# Solutions

## `compute_incident_metrics`

Validating monotonic non-negative timestamps prevents negative TTD/TTM/MTTR metrics in incident reports.
This runs in O(1) time and O(1) space.

## `summarize_blast_radius`

One pass over the request log aggregates 5xx count, unique affected tenants, and per-endpoint failure counts with deterministic alphabetical tie-breaking.
For n requests and t unique tenants, this takes O(n + t log t) time and O(t) extra space.

## `audit_postmortem`

Checking each structural and blamelessness rule independently surfaces all gaps in one pass so teams can fix postmortems before review.
For m timeline events and a action items, this runs in O(m + a) time and O(1) extra space.
