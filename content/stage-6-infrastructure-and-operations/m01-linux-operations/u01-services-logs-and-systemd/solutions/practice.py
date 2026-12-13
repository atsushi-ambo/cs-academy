def parse_unit_section(lines, section):
    current = None
    result = {}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1].strip()
            continue
        if current == section and "=" in line:
            key, value = line.split("=", 1)
            result[key.strip()] = value.strip()
    return result


def filter_journal(entries, unit, min_priority):
    return [
        entry["message"]
        for entry in entries
        if entry["unit"] == unit and entry["priority"] <= min_priority
    ]


def service_health(active_state, sub_state, restarts, max_restarts):
    if restarts >= max_restarts:
        return "crashloop"
    if active_state == "active" and sub_state == "running":
        return "healthy" if restarts == 0 else "degraded"
    return "down"
