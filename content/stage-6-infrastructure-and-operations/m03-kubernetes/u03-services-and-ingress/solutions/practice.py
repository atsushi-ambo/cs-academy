def build_endpoints(pods, selector, target_port):
    endpoints = [
        f"{pod['ip']}:{target_port}"
        for pod in pods
        if pod["ready"] and all(pod["labels"].get(k) == v for k, v in selector.items())
    ]
    return sorted(endpoints)


def route_ingress(rules, host, path):
    matches = []
    for rule in rules:
        if rule["host"] != host:
            continue
        prefix = rule["path_prefix"]
        if prefix == "/":
            matched = path.startswith("/")
        else:
            trimmed = prefix.rstrip("/")
            matched = path == trimmed or path.startswith(trimmed + "/")
        if matched:
            matches.append(rule)
    if not matches:
        return None
    best = max(matches, key=lambda r: len(r["path_prefix"]))
    return (best["service"], best["port"])


def service_dns_name(service, namespace="default", cluster_domain="cluster.local"):
    allowed = set("abcdefghijklmnopqrstuvwxyz0123456789-")
    for label in (service, namespace):
        if (
            not isinstance(label, str)
            or not (1 <= len(label) <= 63)
            or label[0] == "-"
            or label[-1] == "-"
            or any(ch not in allowed for ch in label)
        ):
            raise ValueError(f"Invalid DNS label: {label!r}")
    return f"{service}.{namespace}.svc.{cluster_domain}"
