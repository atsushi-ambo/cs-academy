def check_rack_power_redundancy(nodes_kw, feed_a_limit_kw, feed_b_limit_kw):
    """Evaluate whether a rack survives the loss of a single power feed.

    Compute total_kw = round(sum(nodes_kw), 2).
    The surviving capacity after losing one feed is min(feed_a_limit_kw, feed_b_limit_kw).

    Return a dict:
        {
            "total_kw": float,
            "survives_single_feed_loss": bool,
            "headroom_kw": float,  # round(surviving_limit - total_kw, 2)
        }
    """
    raise NotImplementedError("Implement check_rack_power_redundancy")


def audit_golden_bom(inventory, expected_bom):
    """Compare node component versions against an expected Golden BOM.

    Args:
        inventory: dict mapping node_name -> {component: version}
        expected_bom: dict mapping component -> version

    Return a dict:
        {
            "compliant": sorted list of compliant node names,
            "drift": {
                node_name: {
                    "missing": sorted list of missing component names,
                    "mismatched": {
                        component: {"actual": actual_version, "expected": expected_version}
                    },
                }
            },
        }
    Only include non-compliant nodes in "drift".
    """
    raise NotImplementedError("Implement audit_golden_bom")


def plan_provisioning_resume(node_stages):
    """Plan safe, idempotent resume actions for a bare-metal provisioning pipeline.

    Pipeline order:
        ["discovered", "pxe_booted", "os_installed", "configured", "accepted", "in_service"]

    Args:
        node_stages: dict mapping node_name -> {"stage": str, "failed": bool}

    Rules:
        - Raise ValueError if a node's stage is not in the pipeline (even if failed=True).
        - Nodes with failed=True go into "quarantined" (sorted).
        - Healthy nodes at "in_service" go into "ready" (sorted).
        - Other healthy nodes go into "resume_at" mapped to the next pipeline stage.

    Return:
        {"ready": [...], "resume_at": {node: next_stage}, "quarantined": [...]}
    """
    raise NotImplementedError("Implement plan_provisioning_resume")
