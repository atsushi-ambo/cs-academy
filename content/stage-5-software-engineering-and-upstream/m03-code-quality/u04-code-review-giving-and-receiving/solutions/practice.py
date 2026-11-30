def actionable_note(note):
    for field in ("location", "evidence", "request"):
        if note.get(field, "").strip() == "":
            return False
    return True


def open_blockers(findings):
    result = []
    for finding_id, severity, verification, status in findings:
        if severity == "blocker" and verification == "confirmed" and status == "open":
            result.append(finding_id)
    return result


def review_status(findings):
    has_unchecked = False
    for _, severity, verification, status in findings:
        if status != "open":
            continue
        if severity == "blocker" and verification == "confirmed":
            return "changes requested"
        if verification == "unchecked":
            has_unchecked = True
    if has_unchecked:
        return "verify claims"
    return "ready for approval"
