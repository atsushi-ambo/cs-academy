def build_trace_summary(spans):
    """Summarize a list of OpenTelemetry span dicts."""
    if not spans:
        return {
            "root_id": None,
            "span_count": 0,
            "error_count": 0,
            "slowest_service": None,
        }
    root_id = next((span["id"] for span in spans if span["parent"] is None), None)
    error_count = sum(1 for span in spans if span["error"])
    slowest_service = min(
        spans,
        key=lambda span: (-span["duration_ms"], span["service"]),
    )["service"]
    return {
        "root_id": root_id,
        "span_count": len(spans),
        "error_count": error_count,
        "slowest_service": slowest_service,
    }


def compute_error_budget(total_req, bad_req, slo_pct):
    """Compute SLI percentage and error budget metrics."""
    if total_req <= 0 or bad_req < 0 or bad_req > total_req or not (0 < slo_pct < 100):
        raise ValueError("Invalid request counts or SLO percentage")
    allowed = total_req * (1 - slo_pct / 100.0)
    consumed_pct = round(100.0 * bad_req / allowed, 2)
    remaining_errors = round(allowed - bad_req, 2)
    return {
        "sli_pct": round(100.0 * (total_req - bad_req) / total_req, 3),
        "consumed_pct": consumed_pct,
        "remaining_errors": remaining_errors,
        "exhausted": bad_req > allowed,
    }


def burn_rate_alert(short_err_rate, long_err_rate, slo_pct, threshold=14.4):
    """Evaluate a multi-window SLO burn-rate alert."""
    if not (0 < slo_pct < 100) or short_err_rate < 0 or long_err_rate < 0:
        raise ValueError("Invalid burn-rate inputs")
    allowed_rate = 1 - slo_pct / 100.0
    sb = short_err_rate / allowed_rate
    lb = long_err_rate / allowed_rate
    return {
        "alert": sb >= threshold and lb >= threshold,
        "short_burn": round(sb, 2),
        "long_burn": round(lb, 2),
    }
