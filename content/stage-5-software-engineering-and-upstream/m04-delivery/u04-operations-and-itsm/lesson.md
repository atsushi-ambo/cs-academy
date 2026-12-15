# Operations and IT service management basics

## Why
Software spends most of its life in production. IT Service Management (ITSM) gives teams a calm, repeatable structure for triaging outages, measuring recovery speed, and shipping changes safely.

## Diagram
```text
Alert -> Incident (restore fast, track MTTR/SLA) -> Problem (postmortem & root cause) -> Change (prevent recurrence)
```

## Example
```python
sla = {"P1": 60, "P2": 240}
incidents = [("INC-1", "P1", 40), ("INC-2", "P1", 85)]
breaches = [i for i, p, mins in incidents if mins > sla[p]]
print("SLA breaches:", breaches)
```

## Common mistakes
- Debugging root cause for hours during an active P1 outage instead of rolling back first to restore service.
- Blaming individuals in postmortems instead of fixing missing guardrails, alerts, or tests.
- Deploying risky normal changes during a change-freeze window without review.

## Real-world use
ITIL 4 and Site Reliability Engineering (SRE) teams use priority matrices, SLAs, MTTR dashboards, and blameless postmortems to operate high-availability services.

## Summary
Restore service first (Incident), eliminate root causes second (Problem), and gate production deployments by risk and freeze policies (Change).
