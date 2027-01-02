# Solutions for OpenTelemetry Traces, SLI/SLOs, and Error Budgets

## `build_trace_summary`

Return the empty-trace dictionary immediately if `spans` is empty so `min()` never raises `ValueError`. Otherwise scan for the first span with `parent is None` (defaulting to `None` if no root span is present), count spans with `error` set to `True`, and pick the slowest single span using `min(spans, key=lambda span: (-span["duration_ms"], span["service"]))["service"]`. Negating `duration_ms` selects the largest duration while ascending `service` breaks ties deterministically.

## `compute_error_budget`

Validate all preconditions first (`total_req > 0`, `0 <= bad_req <= total_req`, and `0 < slo_pct < 100`), raising `ValueError` on violation. Compute `allowed = total_req * (1 - slo_pct / 100.0)`, then calculate `sli_pct` (rounded to 3 decimal places), `consumed_pct` (2 decimal places), `remaining_errors` (2 decimal places, unclamped so overspend is visible), and `exhausted = bad_req > allowed`.

## `burn_rate_alert`

Reject invalid SLO bounds (`not (0 < slo_pct < 100)`) or negative error rates with `ValueError`. Divide each error rate by `1 - slo_pct / 100.0` to obtain the short and long burn rates. Fire the alert (`"alert": True`) only when both `sb >= threshold` and `lb >= threshold`, and return both burn rates rounded to 2 decimal places.
