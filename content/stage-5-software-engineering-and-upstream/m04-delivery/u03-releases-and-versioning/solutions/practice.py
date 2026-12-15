def sort_versions(versions):
    return sorted(
        versions,
        key=lambda v: tuple(int(part) for part in v.lstrip("v").split(".")),
    )


def next_version(current, commits):
    major, minor, patch = (int(part) for part in current.split("."))
    has_breaking = False
    has_feat = False
    has_fix = False
    for msg in commits:
        prefix, sep, _ = msg.partition(":")
        if not sep:
            continue
        if prefix.endswith("!") or "BREAKING CHANGE" in msg:
            has_breaking = True
        elif prefix == "feat":
            has_feat = True
        elif prefix == "fix":
            has_fix = True
    if has_breaking:
        return f"{major + 1}.0.0"
    if has_feat:
        return f"{major}.{minor + 1}.0"
    if has_fix:
        return f"{major}.{minor}.{patch + 1}"
    return current


def build_changelog(commits):
    log = {"breaking": [], "features": [], "fixes": []}
    for msg in commits:
        prefix, sep, desc = msg.partition(":")
        if not sep:
            continue
        cleaned = desc.strip()
        if prefix.endswith("!"):
            log["breaking"].append(cleaned)
        elif prefix == "feat":
            log["features"].append(cleaned)
        elif prefix == "fix":
            log["fixes"].append(cleaned)
    return log
