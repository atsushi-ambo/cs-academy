# Terminal Lab: DAG Planning, Drift Detection, and Policy Guards

Run these self-contained Python 3 experiments in your macOS or Linux terminal to observe topological ordering, three-way drift classification, and destructive policy guards.

## Step 1: Run the DAG planner

```sh
python3 - <<'EOF'
import heapq

def topo_apply_order(resources):
    for res, deps in resources.items():
        for dep in deps:
            if dep not in resources:
                raise ValueError(f"missing dependency: {dep}")
    in_degree = {res: len(set(deps)) for res, deps in resources.items()}
    dependents = {res: [] for res in resources}
    for res, deps in resources.items():
        for dep in set(deps):
            dependents[dep].append(res)
    heap = [res for res, deg in in_degree.items() if deg == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for nxt in dependents[node]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(heap, nxt)
    if len(order) != len(resources):
        raise ValueError("dependency cycle detected")
    return order

infra = {
    "app": ["subnet", "sg"],
    "subnet": ["vpc"],
    "sg": ["vpc"],
    "vpc": [],
}
print("apply order:", topo_apply_order(infra))
EOF
```

Expected output:

```text
apply order: ['vpc', 'sg', 'subnet', 'app']
```

## Step 2: Classify three-way drift and check policy guards

```sh
python3 - <<'EOF'
def detect_iac_drift(state, live, desired):
    missing = object()
    in_sync, external_drift, pending_apply = [], [], []
    for key in sorted(set(state) | set(live) | set(desired)):
        s = state.get(key, missing)
        l = live.get(key, missing)
        d = desired.get(key, missing)
        if l != s:
            external_drift.append(key)
        elif d != s:
            pending_apply.append(key)
        else:
            in_sync.append(key)
    return {
        "in_sync": in_sync,
        "external_drift": external_drift,
        "pending_apply": pending_apply,
    }

def evaluate_plan_guards(plan_actions, protected_types):
    protected = set(protected_types)
    blocked = [
        a["address"]
        for a in plan_actions
        if a["action"] in ("delete", "replace") and a["type"] in protected
    ]
    return {"allowed": len(blocked) == 0, "blocked": blocked}

state = {"vpc.main": "10.0.0.0/16", "sg.web": "443", "db.primary": "v1", "opt": None}
live = {"vpc.main": "10.0.0.0/16", "sg.web": "22", "db.primary": "v1"}
desired = {"vpc.main": "10.0.0.0/16", "sg.web": "443", "db.primary": "v2", "cache.app": "v1"}
print("drift:", detect_iac_drift(state, live, desired))

plan = [
    {"address": "vpc.main", "type": "vpc", "action": "update"},
    {"address": "db.primary", "type": "rds_instance", "action": "replace"},
    {"address": "cache.app", "type": "redis", "action": "create"},
]
print("guard:", evaluate_plan_guards(plan, ["rds_instance", "vpc"]))
EOF
```

Expected output:

```text
drift: {'in_sync': ['vpc.main'], 'external_drift': ['opt', 'sg.web'], 'pending_apply': ['cache.app', 'db.primary']}
guard: {'allowed': False, 'blocked': ['db.primary']}
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, add `"vpc": ["app"]` to `infra` and rerun. Observe how `ValueError: dependency cycle detected` stops the plan immediately.
2. In Step 2, replace `missing = object()` with `missing = None` and rerun. Notice how `opt` falsely disappears from `external_drift` and jumps into `in_sync`!
3. In Step 2, change `a["action"] in ("delete", "replace")` to `a["action"] == "delete"` and rerun. Observe how the destructive `replace` on `db.primary` slips through as `allowed: True`.

## Checklist

- [ ] You saw the deterministic apply order `['vpc', 'sg', 'subnet', 'app']`.
- [ ] You confirmed `opt` is detected as `external_drift` only with a unique `object()` sentinel.
- [ ] You broke the DAG with a cycle and saw `ValueError` raised.
- [ ] You saw why omitting `"replace"` lets destructive database recreations bypass policy guards.
