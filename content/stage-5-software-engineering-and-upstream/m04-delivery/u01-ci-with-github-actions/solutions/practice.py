def expand_matrix(axes, exclude=None):
    import itertools
    keys = list(axes.keys())
    if not keys:
        return []
    excluded = exclude or []
    combos = []
    for values in itertools.product(*(axes[k] for k in keys)):
        combo = dict(zip(keys, values))
        if any(all(combo.get(k) == v for k, v in rule.items()) for rule in excluded):
            continue
        combos.append(combo)
    return combos


def workflow_waves(jobs):
    remaining = set(jobs.keys())
    done = set()
    waves = []
    while remaining:
        wave = sorted(j for j in remaining if set(jobs[j]) <= done)
        if not wave:
            raise ValueError("invalid workflow")
        waves.append(wave)
        done.update(wave)
        remaining.difference_update(wave)
    return waves


def pr_gate_report(required, results):
    failing = []
    pending = []
    for check in required:
        status = results.get(check, "pending")
        if status == "fail":
            failing.append(check)
        elif status != "pass":
            pending.append(check)
    failing.sort()
    pending.sort()
    return {
        "can_merge": len(failing) == 0 and len(pending) == 0,
        "failing": failing,
        "pending": pending,
    }
