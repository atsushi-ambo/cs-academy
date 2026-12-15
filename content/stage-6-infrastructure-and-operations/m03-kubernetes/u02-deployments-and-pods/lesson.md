# Deployments and Pods

## Why
Running a single container is easy; keeping two or three healthy copies running across crashes is what Kubernetes Deployments automate.

## The ownership chain

```text
Deployment  --manages-->  ReplicaSet  --keeps N matching-->  Pods (ephemeral)
```

- **Pod**: one or more containers sharing an IP and storage volumes. Ephemeral.
- **ReplicaSet**: ensures `replicas` Pods matching `selector` exist.
- **Deployment**: declares desired Pod template and replica count, and orchestrates updates.

## Example Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: notes-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: notes-api
  template:
    metadata:
      labels:
        app: notes-api
    spec:
      containers:
        - name: api
          image: notes-api:1.0
          ports:
            - containerPort: 8000
```

## Debugging Pod failures
- `kubectl get pods` — check phase (`Pending`, `Running`, `CrashLoopBackOff`, `ImagePullBackOff`).
- `kubectl describe pod <pod>` — read scheduling events, image pull errors, and exit codes.
- `kubectl logs <pod> --previous` — view stdout/stderr from the last crashed attempt.

## Summary
Always wrap stateless workloads in a Deployment, keep `selector.matchLabels` aligned with `template.metadata.labels`, and use `describe` + `logs` to debug failing Pods.
