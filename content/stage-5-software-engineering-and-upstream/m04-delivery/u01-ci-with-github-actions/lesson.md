# CI with GitHub Actions

## Why
Manual testing before merging is easy to forget and hard to reproduce across laptops. Continuous Integration (CI) runs your linter, unit tests, and build in a clean runner on every pull request automatically.

## Diagram
```text
PR opened -> [lint, unit_test (matrix)] -> build -> required checks green -> merge to main
```

## Example
```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pytest
```

## Common mistakes
- Leaving CI optional instead of enforcing required status checks via branch protection.
- Running slow sequential jobs when `lint` and `test` could run in parallel waves.
- Forgetting to pin dependency versions, causing builds to break unpredictably.

## Real-world use
Almost every modern GitHub repository uses `.github/workflows/*.yml` to verify formatting, types, unit tests, and container builds before any reviewer even looks at a PR.

## Summary
Model CI as a DAG of parallel job waves, use matrix builds for multi-environment coverage, and enforce required status checks with branch protection.
