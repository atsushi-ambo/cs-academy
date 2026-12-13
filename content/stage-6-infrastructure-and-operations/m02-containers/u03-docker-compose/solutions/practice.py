def startup_order(depends_on):
    remaining = {svc: set(deps) for svc, deps in depends_on.items()}
    order = []
    while remaining:
        ready = sorted(svc for svc, deps in remaining.items() if not deps)
        if not ready:
            raise ValueError("Circular dependency detected")
        chosen = ready[0]
        order.append(chosen)
        del remaining[chosen]
        for deps in remaining.values():
            deps.discard(chosen)
    return order


def validate_compose_service(service_name, config):
    warnings = []
    env = config.get("environment") or {}
    if any("@localhost" in str(v) or "@127.0.0.1" in str(v) for v in env.values()):
        warnings.append("uses_localhost_db")
    image = str(config.get("image") or "").lower()
    if "postgres" in image:
        if not config.get("healthcheck"):
            warnings.append("missing_healthcheck_for_db")
        if not config.get("volumes"):
            warnings.append("unpersisted_db_data")
    return warnings


def parse_port_mappings(ports):
    parsed = []
    for entry in ports:
        parts = entry.split(":")
        if len(parts) == 2:
            host_ip = "0.0.0.0"
            host_port, container_port = int(parts[0]), int(parts[1])
        elif len(parts) == 3:
            host_ip = parts[0]
            host_port, container_port = int(parts[1]), int(parts[2])
        else:
            raise ValueError(f"Invalid port mapping: {entry}")
        parsed.append({
            "host_ip": host_ip,
            "host_port": host_port,
            "container_port": container_port,
        })
    return parsed
