# Image security and small images

## Why
Every extra package in a container image slows deployments and adds potential vulnerabilities. Good production images are small, reproducible, non-root, and free of baked-in secrets.

## Multi-stage Dockerfile pattern

```dockerfile
FROM python:3.13-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.13-slim
RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY --chown=appuser:appuser . .
USER appuser
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Four non-negotiable security rules
1. **No secrets in images**: never bake `.env`, API keys, or private keys into `COPY`, `ENV`, or `ARG`. Earlier layers stay in the image even if deleted later.
2. **Run as non-root**: add `USER appuser` before `CMD`.
3. **Pin base images**: use explicit versions (or `@sha256:...` digests), never `:latest`.
4. **Scan in CI**: run `trivy image` or `docker scout cves` and gate releases on fixable `CRITICAL`/`HIGH` CVEs.

## Summary
Shrink the attack surface with multi-stage builds, drop root privileges with `USER`, keep secrets out of layers, and scan images before shipping.
