def select_pv_for_pvc(pvs, pvc):
    matches = [
        pv
        for pv in pvs
        if pv["status"] == "Available"
        and pv["storage_class"] == pvc["storage_class"]
        and pvc["access_mode"] in pv["access_modes"]
        and pv["capacity_gi"] >= pvc["request_gi"]
    ]
    if not matches:
        return None
    best = min(matches, key=lambda pv: (pv["capacity_gi"], pv["name"]))
    return best["name"]


def stateful_pod_dns(sts_name, ordinal, service_name, namespace):
    return f"{sts_name}-{ordinal}.{service_name}.{namespace}.svc.cluster.local"


def reclaim_outcome(reclaim_policy, pvc_deleted):
    if not pvc_deleted:
        return "Bound"
    if reclaim_policy == "Retain":
        return "Released"
    if reclaim_policy == "Delete":
        return "Deleted"
    return "Available"
