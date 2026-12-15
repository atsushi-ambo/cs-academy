# Probes, resources, and failures

## Why
A running process is not always a healthy service. It might be deadlocked, still warming up, or leaking memory. Kubernetes uses probes and resource requests/limits to detect trouble automatically and protect the rest of the node.

## Three probes, two actions

```text
Readiness probe fails >= threshold  --> remove Pod from Service endpoints (no restart)
Liveness probe fails  >= threshold  --> kill and restart container
Startup probe fails   >= threshold  --> kill and restart container (gives slow apps time first)
```

## Requests vs limits

- **Requests** tell the scheduler how much CPU (millicores, e.g. `250m`) and memory (`MiB`) a Pod needs to be placed on a node.
- **Limits** cap runtime usage:
  - Exceeding the **CPU limit** causes **CPU throttling** (slower execution, no kill).
  - Exceeding the **memory limit** causes **OOMKilled** (the Linux kernel kills the container with exit code `137`).
- Repeated crashes trigger **CrashLoopBackOff**, where kubelet waits longer between restarts (10s, 20s, 40s, up to 5m).

## Example

```python
kind = "readiness"
failures = 3
threshold = 3
action = "remove_from_service" if failures >= threshold else "healthy"
print(action)
```

Expected output:

```text
remove_from_service
```

## Common mistakes
- Putting an external database check in a **liveness** probe: if the database blips, Kubernetes restarts every app Pod at once instead of just marking them unready.
- Omitting memory limits, allowing one leaky Pod to starve neighboring Pods on the same node.
- Ignoring exit code `137` and blaming application bugs without checking memory usage.

## Real-world use
Use readiness probes to drain traffic cleanly during overload or dependency outages, and keep liveness probes lightweight (testing only that the process itself is not wedged). Inspect `kubectl describe pod` for `Last State: Terminated (Reason: OOMKilled, Exit Code: 137)`.

## Model explanation
A failing readiness probe removes the Pod from Service endpoints without restarting it, while a failing liveness probe restarts the container. Exceeding a memory limit triggers OOMKilled (exit code 137), and repeated failures enter CrashLoopBackOff with exponential backoff.

## Summary
Match each probe to its job, set realistic CPU/memory requests and limits, and read exit codes and events to distinguish OOMKilled from application crashes.
