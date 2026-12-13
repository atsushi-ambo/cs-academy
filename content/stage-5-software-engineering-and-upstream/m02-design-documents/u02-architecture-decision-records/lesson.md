# Architecture Decision Records (ADR)

## Why
Six months after a major choice, nobody remembers *why* the team picked PostgreSQL over MongoDB or REST over gRPC. ADRs keep short, durable records of significant technical decisions right inside the Git repository.

## Diagram
```text
ADR-0001 (Accepted) --[requirements change]--> ADR-0001 (Superseded by 0004)
                                           \-> ADR-0004 (Accepted)
```

## Example
```markdown
# ADR-0001: Use SQLite for local learning progress
- Status: Accepted
- Context: Users run the app locally on one laptop without running a database server.
- Decision: Store progress in a single SQLite file with JSON export for backups.
- Consequences: Zero setup and easy backups; not suited for multi-user cloud hosting.
```

## Common mistakes
- Editing or deleting old ADRs instead of superseding them with a new ADR.
- Writing only positive consequences and hiding trade-offs.
- Writing ADRs for trivial style choices instead of architecturally significant decisions.

## Real-world use
Open-source projects and enterprise engineering teams store numbered Markdown ADRs in `docs/adr/` and review them in Pull Requests alongside code changes.

## Summary
Record Context, Decision, and Consequences in numbered, immutable ADRs, and supersede old records whenever architecture evolves.
