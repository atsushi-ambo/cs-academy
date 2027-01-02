def evaluate_acceptance_gate(report, thresholds):
    """Evaluate a GPU node acceptance report against threshold limits."""
    reasons = []
    if not report["bom_ok"]:
        reasons.append("bom_mismatch")
    if not report["dcgm_ok"]:
        reasons.append("dcgm_failed")
    if report["max_temp_c"] > thresholds["max_temp_c"]:
        reasons.append("over_temperature")
    if report["uncorrectable_ecc"] > 0:
        reasons.append("ecc_uncorrectable")
    if report["critical_xids"] > 0:
        reasons.append("critical_xid")

    busbw = report["nccl_busbw_gbps"]
    if busbw is None:
        reasons.append("nccl_missing")
    elif busbw < thresholds["min_busbw_gbps"]:
        reasons.append("nccl_below_threshold")

    if not report["smoke_job_ok"]:
        reasons.append("smoke_job_failed")

    return {"passed": len(reasons) == 0, "reasons": reasons}


def triage_xid_incident(xid_codes):
    """Classify a sequence of integer NVIDIA Xid codes into an action string."""
    if not xid_codes:
        return "healthy"

    codes = set(xid_codes)
    rma_codes = {48, 74, 79, 95}
    drain_codes = {63, 64, 94}
    app_codes = {13, 31, 43}

    if codes & rma_codes:
        return "rma_quarantine"
    if codes & drain_codes:
        return "drain_reset_retest"
    if codes & app_codes:
        return "app_or_driver_check"
    return "manual_investigation"


def compute_fleet_ops_metrics(
    allocated_gpu_h,
    available_gpu_h,
    active_compute_h,
    goodput_h,
    mttr_mins,
):
    """Compute four rounded GPU fleet operations KPIs."""
    if available_gpu_h <= 0:
        raise ValueError("available_gpu_h must be greater than 0")

    allocation_rate_pct = round(100 * allocated_gpu_h / available_gpu_h, 1)
    if allocated_gpu_h == 0:
        utilization_pct = 0.0
        goodput_pct = 0.0
    else:
        utilization_pct = round(100 * active_compute_h / allocated_gpu_h, 1)
        goodput_pct = round(100 * goodput_h / allocated_gpu_h, 1)

    mean_mttr_min = 0.0 if not mttr_mins else round(sum(mttr_mins) / len(mttr_mins), 1)

    return {
        "allocation_rate_pct": allocation_rate_pct,
        "utilization_pct": utilization_pct,
        "goodput_pct": goodput_pct,
        "mean_mttr_min": mean_mttr_min,
    }
