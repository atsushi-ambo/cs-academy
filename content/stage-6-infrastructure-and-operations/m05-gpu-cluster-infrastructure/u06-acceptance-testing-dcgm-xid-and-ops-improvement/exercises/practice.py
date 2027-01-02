def evaluate_acceptance_gate(report, thresholds):
    """Evaluate a GPU node acceptance report against threshold limits.

    ``report`` contains:
        - ``bom_ok`` (bool)
        - ``dcgm_ok`` (bool)
        - ``max_temp_c`` (float)
        - ``uncorrectable_ecc`` (int)
        - ``critical_xids`` (int)
        - ``nccl_busbw_gbps`` (float | None)
        - ``smoke_job_ok`` (bool)

    ``thresholds`` contains:
        - ``max_temp_c`` (float)
        - ``min_busbw_gbps`` (float)

    Collect all failing reason strings in this exact fixed order:
        1. "bom_mismatch"         if not report["bom_ok"]
        2. "dcgm_failed"          if not report["dcgm_ok"]
        3. "over_temperature"     if report["max_temp_c"] > thresholds["max_temp_c"]
        4. "ecc_uncorrectable"    if report["uncorrectable_ecc"] > 0
        5. "critical_xid"         if report["critical_xids"] > 0
        6. "nccl_missing"         if report["nccl_busbw_gbps"] is None
        7. "nccl_below_threshold" if nccl_busbw_gbps < thresholds["min_busbw_gbps"]
        8. "smoke_job_failed"     if not report["smoke_job_ok"]

    Return:
        {"passed": len(reasons) == 0, "reasons": reasons}
    """
    raise NotImplementedError("Implement evaluate_acceptance_gate")


def triage_xid_incident(xid_codes):
    """Classify a sequence of integer NVIDIA Xid codes into an action string.

    Groups:
        - Hardware / RMA: {48, 74, 79, 95} -> "rma_quarantine"
        - Resettable / contained: {63, 64, 94} -> "drain_reset_retest"
        - App / driver faults: {13, 31, 43} -> "app_or_driver_check"

    Rules:
        - Empty input -> "healthy"
        - If codes match multiple groups, choose highest priority:
          "rma_quarantine" > "drain_reset_retest" > "app_or_driver_check"
        - Non-empty input matching none of the groups above -> "manual_investigation"
    """
    raise NotImplementedError("Implement triage_xid_incident")


def compute_fleet_ops_metrics(
    allocated_gpu_h,
    available_gpu_h,
    active_compute_h,
    goodput_h,
    mttr_mins,
):
    """Compute four rounded GPU fleet operations KPIs.

    Raise ``ValueError`` if ``available_gpu_h <= 0``.

    Return a dict with values rounded to 1 decimal place:
        - ``allocation_rate_pct``: 100 * allocated_gpu_h / available_gpu_h
        - ``utilization_pct``: 100 * active_compute_h / allocated_gpu_h (0.0 if allocated_gpu_h == 0)
        - ``goodput_pct``: 100 * goodput_h / allocated_gpu_h (0.0 if allocated_gpu_h == 0)
        - ``mean_mttr_min``: sum(mttr_mins) / len(mttr_mins) (0.0 if mttr_mins is empty)
    """
    raise NotImplementedError("Implement compute_fleet_ops_metrics")
