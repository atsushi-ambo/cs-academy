# ConfigMaps and Secrets

## Why
The same container image should run in development, staging, and production without rebuilding. Keeping settings and credentials outside the image prevents secrets from leaking into container registries and Git history.

## ConfigMap vs Secret

```text
ConfigMap (plain text)  --> LOG_LEVEL=info, APP_PORT=8080
Secret (base64 in YAML) --> DB_PASSWORD=c2VjcmV0 (decodes to "secret")
Pod container           <-- env / envFrom / mounted files
```

- **ConfigMaps** store non-sensitive key-value pairs or config files.
- **Secrets** store passwords, API tokens, and TLS keys. Kubernetes stores Secret `data` fields as **base64** strings so arbitrary bytes fit cleanly in YAML/JSON.
- Base64 is **encoding, not encryption**: anyone who can read the Secret can decode it instantly. Protect Secrets with RBAC and encryption at rest in etcd.

## Example

```python
import base64

encoded = "c2VjcmV0"
decoded = base64.b64decode(encoded).decode("utf-8")
print(decoded)
```

Expected output:

```text
secret
```

## Common mistakes
- Assuming base64 hides a password: base64 is reversible without any key.
- Printing the entire environment dictionary to application logs, exposing Secret values.
- Baking `.env` files or API keys into a Docker image instead of injecting them at runtime.

## Real-world use
Mount a ConfigMap as a file when an app reloads config from disk, or inject keys via `envFrom`. Restrict `get`/`list` access on Secrets using RBAC, enable encryption at rest, and always redact secret keys in startup logs.

## Model explanation
Base64 only encodes bytes as ASCII text and uses no secret key, so anyone who reads the manifest can decode it. We still use Kubernetes Secrets because we can restrict access with RBAC, enable encryption at rest in etcd, and avoid committing credentials into images or Git.

## Summary
Put non-sensitive settings in ConfigMaps, put credentials in Secrets protected by RBAC and encryption at rest, and redact secret values before logging.
