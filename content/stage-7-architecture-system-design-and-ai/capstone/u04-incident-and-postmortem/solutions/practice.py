def compute_incident_metrics(started_min, detected_min, mitigated_min, resolved_min):
    if not (0 <= started_min <= detected_min <= mitigated_min <= resolved_min):
        raise ValueError("invalid timeline")
    return {
        "ttd": detected_min - started_min,
        "ttm": mitigated_min - started_min,
        "mttr": resolved_min - started_min,
    }


def summarize_blast_radius(requests):
    total = len(requests)
    errors = 0
    tenants = set()
    ep_counts = {}
    for req in requests:
        if req["status"] >= 500:
            errors += 1
            tenants.add(req["tenant"])
            ep = req["endpoint"]
            ep_counts[ep] = ep_counts.get(ep, 0) + 1
    top_ep = None
    if ep_counts:
        top_ep = min(ep_counts.items(), key=lambda item: (-item[1], item[0]))[0]
    return {
        "total": total,
        "errors": errors,
        "error_rate_pct": round((errors / total) * 100, 2) if total else 0.0,
        "affected_tenants": sorted(tenants),
        "top_failing_endpoint": top_ep,
    }


def audit_postmortem(doc):
    issues = []
    if not isinstance(doc.get("summary"), str) or not doc["summary"].strip():
        issues.append("missing_summary")
    if not isinstance(doc.get("impact"), str) or not doc["impact"].strip():
        issues.append("missing_impact")

    timeline = doc.get("timeline")
    timeline_ok = isinstance(timeline, list) and len(timeline) > 0
    if timeline_ok:
        prev = None
        for entry in timeline:
            if (
                not isinstance(entry, (tuple, list))
                or len(entry) != 2
                or type(entry[0]) is not int
                or not isinstance(entry[1], str)
                or not entry[1].strip()
            ):
                timeline_ok = False
                break
            if prev is not None and entry[0] < prev:
                timeline_ok = False
                break
            prev = entry[0]
    if not timeline_ok:
        issues.append("invalid_timeline")

    root_cause = doc.get("root_cause")
    banned = ("careless", "negligent", "human error only")
    if (
        not isinstance(root_cause, str)
        or not root_cause.strip()
        or any(phrase in root_cause.lower() for phrase in banned)
    ):
        issues.append("blameful_root_cause")

    actions = doc.get("action_items")
    actions_ok = isinstance(actions, list) and len(actions) > 0
    if actions_ok:
        for item in actions:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("owner"), str)
                or not item["owner"].strip()
                or not isinstance(item.get("due_date"), str)
                or not item["due_date"].strip()
                or item.get("priority") not in {"P0", "P1", "P2"}
            ):
                actions_ok = False
                break
    if not actions_ok:
        issues.append("invalid_action_items")

    return sorted(issues)
