# Releases and versioning

## Why
Users and downstream services need to know whether upgrading is safe or will break their code. Semantic Versioning (SemVer) and Conventional Commits turn release numbering and changelogs into predictable, automatable rules.

## Diagram
```text
commits (fix / feat / feat!) -> highest bump (PATCH / MINOR / MAJOR) -> tag vX.Y.Z + changelog
```

## Example
```python
versions = ["v1.10.0", "v1.2.0", "v1.9.1"]
ordered = sorted(versions, key=lambda v: tuple(int(x) for x in v.lstrip("v").split(".")))
print(ordered)
```

## Common mistakes
- Shipping a breaking API change in a minor or patch release.
- Sorting version strings lexicographically (`"1.10.0" < "1.2.0"`).
- Forgetting to reset minor/patch to `0` on a major bump.

## Real-world use
Package managers (pip, npm, Cargo) and CI release bots rely on SemVer and Git tags to resolve safe dependency upgrades and publish automated GitHub Releases.

## Summary
Use `MAJOR.MINOR.PATCH` to signal compatibility, derive bumps from Conventional Commits, and always tag immutable releases so rollback is one command away.
