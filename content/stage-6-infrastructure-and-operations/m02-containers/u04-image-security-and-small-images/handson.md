# Audit a container image locally

These optional commands require Docker locally (not graded).

## 1. Check image size and layer history

```sh
docker images notes-api
docker image history notes-api:dev
```

## 2. Verify the runtime user is non-root

```sh
docker run --rm notes-api:dev id
```

Look for a non-zero UID (e.g. `uid=10001(appuser)`), not `uid=0(root)`.

## 3. Scan for vulnerabilities (if Trivy or Docker Scout is installed)

```sh
trivy image --severity HIGH,CRITICAL notes-api:dev
```

Review whether any high/critical findings have a fixed version available.
