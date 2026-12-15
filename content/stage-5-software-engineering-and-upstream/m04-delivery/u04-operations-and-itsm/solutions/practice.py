def incident_priority(impact, urgency):
    scores = {"high": 3, "medium": 2, "low": 1}
    if impact not in scores or urgency not in scores:
        raise ValueError("unknown level")
    total = scores[impact] + scores[urgency]
    if total == 6:
        return "P1"
    if total == 5:
        return "P2"
    if total >= 3:
        return "P3"
    return "P4"


def incident_metrics(incidents, sla_limits):
    if not incidents:
        return {"mttr": 0.0, "breached_ids": []}
    durations = []
    breached = []
    for inc in incidents:
        duration = inc["resolved_min"] - inc["detected_min"]
        durations.append(duration)
        if duration > sla_limits[inc["priority"]]:
            breached.append(inc["id"])
    return {
        "mttr": round(sum(durations) / len(durations), 2),
        "breached_ids": sorted(breached),
    }


def approved_changes(changes, freeze_active):
    allowed = []
    for change in changes:
        kind = change["kind"]
        if freeze_active:
            if kind == "emergency":
                allowed.append(change["id"])
        else:
            if kind in ("standard", "emergency") or (kind == "normal" and change["reviewed"]):
                allowed.append(change["id"])
    return allowed
