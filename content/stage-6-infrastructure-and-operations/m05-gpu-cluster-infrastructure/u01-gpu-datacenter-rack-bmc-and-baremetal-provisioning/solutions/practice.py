def check_rack_power_redundancy(nodes_kw, feed_a_limit_kw, feed_b_limit_kw):
    """Evaluate whether a rack survives the loss of a single power feed."""
    total_kw = round(sum(nodes_kw), 2)
    surviving_limit = min(feed_a_limit_kw, feed_b_limit_kw)
    headroom_kw = round(surviving_limit - total_kw, 2)
    return {
        "total_kw": total_kw,
        "survives_single_feed_loss": total_kw <= surviving_limit,
        "headroom_kw": headroom_kw,
    }


def audit_golden_bom(inventory, expected_bom):
    """Compare node component versions against an expected Golden BOM."""
    compliant = []
    drift = {}
    for node, actual_components in inventory.items():
        missing = []
        mismatched = {}
        for component, expected_version in expected_bom.items():
            if component not in actual_components:
                missing.append(component)
            elif actual_components[component] != expected_version:
                mismatched[component] = {
                    "actual": actual_components[component],
                    "expected": expected_version,
                }
        if not missing and not mismatched:
            compliant.append(node)
        else:
            drift[node] = {
                "missing": sorted(missing),
                "mismatched": mismatched,
            }
    return {
        "compliant": sorted(compliant),
        "drift": drift,
    }


def plan_provisioning_resume(node_stages):
    """Plan safe, idempotent resume actions for a bare-metal provisioning pipeline."""
    pipeline = [
        "discovered",
        "pxe_booted",
        "os_installed",
        "configured",
        "accepted",
        "in_service",
    ]
    ready = []
    resume_at = {}
    quarantined = []
    for node, info in node_stages.items():
        stage = info["stage"]
        if stage not in pipeline:
            raise ValueError(f"Unknown provisioning stage: {stage}")
        if info.get("failed", False):
            quarantined.append(node)
        elif stage == "in_service":
            ready.append(node)
        else:
            resume_at[node] = pipeline[pipeline.index(stage) + 1]
    return {
        "ready": sorted(ready),
        "resume_at": resume_at,
        "quarantined": sorted(quarantined),
    }
