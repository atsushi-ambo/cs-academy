# Scaling and rolling updates

## Why
Traffic grows during peak hours, and your team ships new releases every week. You need to add replicas for capacity and update container images without dropping live requests.

## How a rolling update moves pods

```text
v1 ReplicaSet: [pod] [pod] [pod] [pod]   (desired = 4)
   maxSurge = 1, maxUnavailable = 1
Step 1: create 1 v2 pod  -> 4 old + 1 new = 5 total
Step 2: terminate 1 v1   -> 3 old + 1 new = 4 total
...
Final:  0 old + 4 new    -> rollout complete
```

Kubernetes uses two limits:
- `maxSurge`: extra pods allowed above `desired` (rounded **up** when given as a percentage).
- `maxUnavailable`: pods allowed to be unavailable below `desired` (rounded **down** when given as a percentage).

## Example

```python
import math

desired = 4
max_surge = math.ceil(desired * 25 / 100)
print(desired + max_surge)
```

Expected output:

```text
5
```

## Common mistakes
- Confusing percentage rounding: Kubernetes rounds `maxSurge` up (`ceil`) and `maxUnavailable` down (`floor`) so a rollout always makes progress while protecting availability.
- Setting both `maxSurge: 0` and `maxUnavailable: 0`: Kubernetes rejects this because no pod can be added or removed.
- Editing a Deployment without checking `kubectl rollout status` or keeping a rollback path ready.

## Real-world use
During a release, watch `kubectl rollout status`. If new pods fail to become Ready, Kubernetes stops terminating old pods so your service keeps serving traffic. Run `kubectl rollout undo` to return to the previous ReplicaSet immediately.

## Model explanation
With desired set to 4, `maxSurge: 25%` rounds up to 1 extra pod (5 total max), and `maxUnavailable: 25%` rounds down to 1 unavailable pod (at least 3 available). If the new image crashes, Kubernetes halts the rollout and keeps old pods serving until we roll back with `kubectl rollout undo`.

## Summary
Scale horizontally by changing `replicas`. Update safely with `maxSurge` and `maxUnavailable`, and roll back to the previous revision if the new pods fail.
