def disk_alerts(mounts, warn_pct=85):
    flagged = [
        m["mount"]
        for m in mounts
        if m["used_pct"] >= warn_pct or m["inode_pct"] >= warn_pct
    ]
    return sorted(flagged)


def memory_pressure(mem_info):
    if "available" in mem_info:
        available = mem_info["available"]
    else:
        available = mem_info["free"] + mem_info["buffers"] + mem_info["cached"]
    ratio = available / mem_info["total"]
    if ratio < 0.10:
        return "critical"
    if ratio < 0.20:
        return "warning"
    return "ok"


def triage_host(metrics):
    alerts = []
    if any(m["used_pct"] >= 85 or m["inode_pct"] >= 85 for m in metrics["mounts"]):
        alerts.append("disk")
    mem = metrics["memory"]
    available = mem["available"] if "available" in mem else mem["free"] + mem["buffers"] + mem["cached"]
    if available / mem["total"] < 0.20:
        alerts.append("memory")
    if metrics["load_1m"] > metrics["cores"]:
        alerts.append("cpu")
    return alerts
