# Terminal Lab: OpenTelemetry Traces, Error Budgets, and Burn-Rate Alerts

Run these self-contained Python 3 experiments in your macOS or Linux terminal to summarize a distributed trace, calculate an SLO error budget, and verify multi-window burn-rate alerting.

## Step 1: Summarize a distributed trace

```sh
python3 - <<'EOF'
def build_trace_summary(spans):
    if not spans:
        return {
            "root_id": None,
            "span_count": 0,
            "error_count": 0,
            "slowest_service": None,
        }
    root_id = next((s["id"] for s in spans if s["parent"] is None), None)
    error_count = sum(1 for s in spans if s["error"])
    slowest_service = min(spans, key=lambda s: (-s["duration_ms"], s["service"]))["service"]
    return {
        "root_id": root_id,
        "span_count": len(spans),
        "error_count": error_count,
        "slowest_service": slowest_service,
    }

trace = [
    {"id": "s2", "parent": "s1", "service": "postgres", "duration_ms": 150.0, "error": True},
    {"id": "s1", "parent": None, "service": "gateway", "duration_ms": 200.0, "error": False},
    {"id": "s3", "parent": "s1", "service": "auth", "duration_ms": 200.0, "error": False},
]
print("summary:", build_trace_summary(trace))
EOF
```

Expected output:

```text
summary: {'root_id': 's1', 'span_count': 3, 'error_count': 1, 'slowest_service': 'auth'}
```

## Step 2: Compute error budget and evaluate burn-rate alert

```sh
python3 - <<'EOF'
def compute_error_budget(total_req, bad_req, slo_pct):
    if total_req <= 0 or bad_req < 0 or bad_req > total_req or not (0 < slo_pct < 100):
        raise ValueError("Invalid SLO or request counts")
    allowed = total_req * (1 - slo_pct / 100.0)
    return {
        "sli_pct": round(100.0 * (total_req - bad_req) / total_req, 3),
        "consumed_pct": round(100.0 * bad_req / allowed, 2),
        "remaining_errors": round(allowed - bad_req, 2),
        "exhausted": bad_req > allowed,
    }

def burn_rate_alert(short_err_rate, long_err_rate, slo_pct, threshold=14.4):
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

print("budget:", compute_error_budget(10000, 12, 99.9))
print("spike :", burn_rate_alert(0.02, 0.005, 99.9))
print("outage:", burn_rate_alert(0.02, 0.018, 99.9))
EOF
```

Expected output:

```text
budget: {'sli_pct': 99.88, 'consumed_pct': 120.0, 'remaining_errors': -2.0, 'exhausted': True}
spike : {'alert': False, 'short_burn': 20.0, 'long_burn': 5.0}
outage: {'alert': True, 'short_burn': 20.0, 'long_burn': 18.0}
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, change `min(spans, ...)` to `max(spans, ...)` while keeping `-s["duration_ms"]`, and rerun. Observe how it reports `'postgres'` (the *fastest* span!) instead of `'auth'`.
2. In Step 2, change `sb >= threshold and lb >= threshold` to `sb >= threshold or lb >= threshold` and rerun. Notice how the transient `spike` now falsely pages on-call (`alert: True`)!
3. In Step 2, pass `slo_pct=100` to `compute_error_budget` and confirm it raises `ValueError` instead of `ZeroDivisionError`.

## Checklist

- [ ] You saw `root_id: 's1'` found even when `s1` was not first in the list.
- [ ] You saw `auth` beat `gateway` on a `200.0 ms` tie.
- [ ] You saw `consumed_pct: 120.0` and `remaining_errors: -2.0` when overspent.
- [ ] You observed why `and` suppresses transient spikes in `burn_rate_alert`.
