# Inspect probes and resource failures in kind

These optional commands run in your own terminal against a local `kind` cluster. They are not graded.

## 1. Run a Pod with a tiny memory limit to observe OOMKilled

```sh
kubectl run oom-demo --image=python:3.12-slim \
  --overrides='{"spec":{"containers":[{"name":"oom-demo","image":"python:3.12-slim","command":["python","-c","x = bytearray(64*1024*1024)"],"resources":{"requests":{"memory":"16Mi"},"limits":{"memory":"32Mi"}}}]}}'
```

## 2. Inspect the container status and events

```sh
kubectl describe pod oom-demo
```

Look for `Reason: OOMKilled` and `Exit Code: 137`, followed by `CrashLoopBackOff` in `kubectl get pod oom-demo`.

## 3. Clean up

```sh
kubectl delete pod oom-demo
```

## Check your notes
- Record the exit code shown under `Last State`.
- Explain why CPU limit violations throttle instead of killing the container.
