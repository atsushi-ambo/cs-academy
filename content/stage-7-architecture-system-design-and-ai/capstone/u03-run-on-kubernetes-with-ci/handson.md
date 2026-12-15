# Hands-on · audit a Kubernetes Deployment manifest locally

Create a scratch directory for your manifest:

```sh
cap_dir=$(mktemp -d) && cd "$cap_dir" && pwd
```

Write a hardened `deployment.yaml` for `triage-api`:

```sh
cat <<'EOF' > "$cap_dir/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: triage-api
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  selector:
    matchLabels:
      app: triage-api
  template:
    metadata:
      labels:
        app: triage-api
    spec:
      containers:
      - name: triage-api
        image: ghcr.io/team/triage-api:sha-9f2c1a
        readinessProbe:
          httpGet:
            path: /readyz
            port: 8080
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8080
        resources:
          requests:
            cpu: 250m
            memory: 256Mi
          limits:
            cpu: 500m
            memory: 512Mi
        securityContext:
          runAsNonRoot: true
EOF
```

Validate the manifest locally with Python (or `kubectl apply --dry-run=client -f deployment.yaml` if `kubectl` is installed):

```sh
python3 - "$cap_dir/deployment.yaml" <<'PY'
import sys
text = open(sys.argv[1]).read()
checks = [
    ("immutable_tag", ":latest" not in text and ":sha-" in text),
    ("readiness", "readinessProbe:" in text),
    ("liveness", "livenessProbe:" in text),
    ("resources", "requests:" in text and "limits:" in text),
    ("non_root", "runAsNonRoot: true" in text),
]
for name, ok in checks:
    print(f"{name}: {'PASS' if ok else 'FAIL'}")
PY
```

- [ ] Confirm all five manifest checks print `PASS`.
- [ ] Temporarily change `:sha-9f2c1a` to `:latest` and verify `immutable_tag: FAIL`.
- [ ] Restore the pinned SHA tag.
