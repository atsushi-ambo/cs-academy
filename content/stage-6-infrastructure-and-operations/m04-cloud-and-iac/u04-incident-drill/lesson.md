# Incident drill: find and fix a broken deployment

## Why
Even with tests and CI, broken deployments happen: a mistyped image tag, a missing Secret key, a wrong readiness port, or a memory leak. Knowing how to triage systematically and mitigate fast keeps a 5-minute hiccup from becoming a 2-hour outage.

## Incident response loop

```text
1. Detect   --> alert fires (high 5xx, pod restarts, unready pods)
2. Triage   --> kubectl get pods / describe pod / logs --previous
3. Mitigate --> restore service first (e.g. kubectl rollout undo)
4. Verify   --> confirm metrics, probes, and error rate return to ok
5. Learn    --> write a blameless postmortem with concrete action items
```

## Common Kubernetes failure signatures

| Signal | Likely root cause |
| --- | --- |
| `ImagePullBackOff` / `ErrImagePull` | Bad image tag or missing registry credentials (`bad_image`) |
| `CreateContainerConfigError` | Missing ConfigMap or Secret referenced by the Pod (`missing_config`) |
| `OOMKilled` / exit code `137` | Container exceeded its memory limit (`oom_killed`) |
| Running but `ready=False` | Readiness probe failing (wrong port/path or slow dependency) (`probe_failing`) |

## Example

```python
pod = {"waiting_reason": "ImagePullBackOff", "oom_killed": False, "ready": False}
print("bad_image" if pod["waiting_reason"] in ("ImagePullBackOff", "ErrImagePull") else "other")
```

Expected output:

```text
bad_image
```

## Common mistakes
- Debugging a broken release in production for 30 minutes while users see errors, instead of rolling back immediately to the last healthy revision.
- Writing a postmortem that blames an engineer ("Alex typed the wrong tag") instead of fixing the system ("CI should verify image existence and run a staging smoke test before prod deploy").
- Stopping after the fix without verifying metrics and error rates actually recovered.

## Real-world use
During an incident, prioritize **mitigation over root-cause perfection**: if a recent deploy broke production and the previous revision was healthy, roll back first. Afterward, capture the exact timeline (detect to resolve) and turn lessons into automated guardrails.

## Model explanation
When a bad deploy triggers `ImagePullBackOff` or failing readiness probes, I first mitigate user impact by rolling back to the previous healthy revision with `kubectl rollout undo` and verifying metrics recover. Then I write a blameless postmortem focusing on systemic fixes—like CI image validation and pre-deploy config checks—rather than blaming an individual.

## Summary
Triage from concrete signals, mitigate user impact first, verify recovery with metrics, and prevent recurrence through blameless postmortems and durable guardrails.
