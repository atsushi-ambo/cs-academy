def audit_image_security(instructions):
    secret_words = ("SECRET", "PASSWORD", "API_KEY", "TOKEN")
    current_user = "root"
    secret_in_env = False
    unpinned_from = False

    for inst, arg in instructions:
        if inst == "USER":
            current_user = arg.strip() or "root"
        elif inst in ("ENV", "ARG") and arg.strip():
            var_name = arg.strip().split("=", 1)[0].split()[0].upper()
            if any(word in var_name for word in secret_words):
                secret_in_env = True
        elif inst == "FROM" and arg.strip():
            image = arg.strip().split()[0]
            if ("@sha256:" not in image and ":" not in image) or image.endswith(":latest"):
                unpinned_from = True

    issues = []
    if current_user in ("root", "0"):
        issues.append("runs_as_root")
    if secret_in_env:
        issues.append("secret_in_env")
    if unpinned_from:
        issues.append("unpinned_from")
    return issues


def estimate_image_size(stages):
    if not stages:
        return 0
    return sum(size for _, size in stages[-1]["layers"])


def filter_blocking_cves(vulnerabilities, block_severities, only_fixable=False):
    blocked = {s.upper() for s in block_severities}
    ids = set()
    for vuln in vulnerabilities:
        if vuln["severity"].upper() not in blocked:
            continue
        if only_fixable and not vuln.get("fixed_version"):
            continue
        ids.add(vuln["id"])
    return sorted(ids)
