def latest_adr(adrs, start_id):
    visited = set()
    current = start_id
    while True:
        if current in visited:
            raise ValueError("cycle")
        visited.add(current)
        nxt = adrs[current]["superseded_by"]
        if nxt is None:
            return current
        current = nxt


def validate_adr(adr):
    errors = []
    required = ("title", "status", "context", "decision", "consequences")
    if any(not isinstance(adr.get(k), str) or not adr.get(k, "").strip() for k in required):
        errors.append("missing_fields")
    status = adr.get("status")
    valid_statuses = {"Proposed", "Accepted", "Deprecated", "Superseded"}
    if status not in valid_statuses:
        errors.append("invalid_status")
    successor = adr.get("superseded_by")
    if status == "Superseded" and successor is None:
        errors.append("missing_successor")
    if status != "Superseded" and successor is not None:
        errors.append("unexpected_successor")
    return sorted(errors)


def active_adr_index(adrs):
    accepted = [a for a in adrs if a["status"] == "Accepted"]
    accepted.sort(key=lambda a: a["id"])
    return [f"ADR-{a['id']:04d}: {a['title']}" for a in accepted]
