# Solutions for What is Kubernetes? Control Plane, Worker Nodes, and Reconciliation

## `reconcile_replicas`

Validate `desired < 0` first and raise `ValueError` for invalid negative targets. Count only active Pods whose `status` is `"Running"` or `"Pending"`, ignoring `"Failed"` and `"Terminating"`. When `active < desired`, return `{"create": desired - active, "delete": []}`. When `active > desired`, take advantage of Python's stable sort: sort active Pods by `name` descending first, then sort by `0 if status == "Pending" else 1`. Slicing the first `active - desired` names deletes `"Pending"` Pods before `"Running"` Pods, breaking ties by lexicographically largest name.

## `schedule_pod`

Model the scheduler's two-phase pipeline. First, filter to nodes where `ready` is `True` and both `free_cpu` and `free_mem_gb` meet the Pod's request. If no node remains, return `None`. Second, pick the best node using `min()` with key `(-(free_cpu - req_cpu), -(free_mem_gb - req_mem), name)`, which maximizes remaining CPU headroom, then remaining memory headroom, and breaks exact ties by the lexicographically smallest node name.

## `diagnose_pod_state`

Evaluate conditions from earliest lifecycle stage and most specific root cause downward: unscheduled Pods are `"Pending"`; image pull errors (`"ImagePullBackOff"` or `"ErrImagePull"`) return `"ImagePullBackOff"`; OOM kills (`oom_killed=True` or `exit_code == 137`) take precedence over generic `"CrashLoopBackOff"` so memory limits are not misdiagnosed; remaining crash signals return `"CrashLoopBackOff"`; `ready=True` returns `"Healthy"`; and any scheduled-but-not-yet-ready Pod without failures falls back to `"Pending"`.
