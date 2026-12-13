# Hands-on · trace handoff budgets, memory compaction, and HITL checkpoints

This is optional. Run the snippet below with `python3` to watch a multi-agent workflow enforce
handoff bounds, compact memory, and pause at a HITL approval gate.

```sh
python3 - <<'PY'
trace = ["triage", "billing", "reviewer"]
for nxt in ("billing", "triage", "billing"):
    if len(trace) >= 6 or trace[-1] == nxt or trace.count(nxt) >= 2:
        print(f"Blocked handoff -> {nxt} | trace={trace}")
        break
    trace.append(nxt)
    print(f"Accepted handoff -> {nxt} | trace={trace}")

budget = 90
episodic = [("e1", 40), ("e2", 30), ("e3", 25)]
semantic = [("s1", 20), ("s2", 25)]
used, kept_ep, kept_sem = 0, [], []
for item in reversed(episodic[-2:]):
    if used + item[1] <= budget:
        kept_ep.append(item[0])
        used += item[1]
kept_ep.reverse()
for item in semantic:
    if used + item[1] <= budget:
        kept_sem.append(item[0])
        used += item[1]
print(f"Compacted memory | episodic={kept_ep} | semantic={kept_sem} | used={used}/{budget}")

action = {"kind": "external_transfer", "amount": 500}
approval = None
decision = "execute" if action["kind"] == "read" else ("execute" if approval == "approved" else "pending_approval")
print(f"HITL gate for {action['kind']}: {decision}")
PY
```

Expect the third handoff to block on `"billing"`, memory compaction to fit `e2, e3, s1` (`75/90`
tokens), and the `external_transfer` action to return `pending_approval`.

- [ ] Run the script and verify the loop stops before `"billing"` runs a third time.
- [ ] Raise `budget` from `90` to `110` so `s2` fits into semantic memory too.
- [ ] Change `approval = None` to `approval = "approved"` and observe the gate decision flip to `execute`.
