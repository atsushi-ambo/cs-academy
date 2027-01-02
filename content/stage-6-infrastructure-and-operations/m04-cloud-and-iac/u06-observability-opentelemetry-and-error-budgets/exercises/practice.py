def build_trace_summary(spans):
    """Summarize a list of OpenTelemetry span dicts.

    Each span has {"id": str, "parent": str | None, "service": str, "duration_ms": float, "error": bool}.
    Return {"root_id": str | None, "span_count": int, "error_count": int, "slowest_service": str | None}.
    Break slowest single-span duration_ms ties by service name ascending.
    For an empty list return {"root_id": None, "span_count": 0, "error_count": 0, "slowest_service": None}.
    """
    raise NotImplementedError("Implement build_trace_summary")


def compute_error_budget(total_req, bad_req, slo_pct):
    """Compute SLI percentage and error budget metrics.

    Raise ValueError if total_req <= 0, bad_req < 0, bad_req > total_req, or not 0 < slo_pct < 100.
    Return:
        - "sli_pct": round(100.0 * (total_req - bad_req) / total_req, 3)
        - "consumed_pct": round(100.0 * bad_req / allowed, 2)
        - "remaining_errors": round(allowed - bad_req, 2)
        - "exhausted": bad_req > allowed
    """
    raise NotImplementedError("Implement compute_error_budget")


def burn_rate_alert(short_err_rate, long_err_rate, slo_pct, threshold=14.4):
    """Evaluate a multi-window SLO burn-rate alert.

    Raise ValueError if not 0 < slo_pct < 100 or if either error rate is negative.
    Fire alert iff BOTH short_burn and long_burn are >= threshold.
    Return {"alert": bool, "short_burn": round(sb, 2), "long_burn": round(lb, 2)}.
    """
    raise NotImplementedError("Implement burn_rate_alert")
