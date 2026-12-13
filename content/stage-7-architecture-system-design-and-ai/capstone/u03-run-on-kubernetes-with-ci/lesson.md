# Run it on Kubernetes with CI

## Why this matters

Shipping a service once is easy; deploying updates safely every day without downtime requires declarative Kubernetes manifests and strict CI release gates.

## Production Deployment checklist

1. **Immutable image tag**: Always pin to a commit SHA or digest (never `:latest`).
2. **Probes**: `/healthz` (liveness: process alive) and `/readyz` (readiness: dependencies reachable).
3. **Resources**: Set both `requests` and `limits` for CPU and memory so the scheduler packs Pods safely and prevents noisy-neighbor OOMs.
4. **Security context**: Set `runAsNonRoot: true` to reduce blast radius.
5. **Rolling update**: Configure `maxUnavailable` and `maxSurge` so capacity stays above your SLO during deploys.

## CI release gates

A CI pipeline should run fast checks first (`lint`, `unit_tests`), then `docker_build` and `manifest_check`, and promote to staging only when every required check explicitly reports `"passed"`.

## Summary

Treat manifests as code, keep readiness and liveness distinct, pin every container image, and require all CI gates to pass before rollout.

### Model answer

A readiness probe removes a Pod from Service traffic when its database is unreachable, while a liveness probe should only check that the application process itself is healthy. If liveness fails on an external database outage, Kubernetes restarts healthy Pods in a crash loop and makes recovery slower. In CI, we ban the mutable `:latest` tag and deploy commit-SHA tags instead so every cluster replica runs the exact tested artifact and rollbacks are deterministic.
