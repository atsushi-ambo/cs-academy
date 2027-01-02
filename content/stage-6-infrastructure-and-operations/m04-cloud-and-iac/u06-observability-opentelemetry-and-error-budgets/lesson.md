# Observability Engineering: OpenTelemetry Traces, SLI/SLOs, and Error Budgets

Good monitoring tells you *that* a system is broken. **Observability** helps you answer *why* it broke—even when the failure mode is brand new. This unit connects three practical pillars used across modern production systems: **OpenTelemetry distributed traces**, **SLI/SLO error budgets**, and **multi-window burn-rate alerts**.

```text
User Request
     |
     v
[api-gateway] (root span, parent=None, 240 ms)
  |-- [auth-service] (parent=s1, 35 ms, error=False)
  +-- [order-service] (parent=s1, 190 ms, error=False)
        +-- [postgres-db] (parent=s3, 155 ms, error=True)  <-- error + hotspot!
```

## 1. OpenTelemetry Distributed Traces and Spans

As defined in the [OpenTelemetry Traces documentation](https://opentelemetry.io/docs/concepts/signals/traces/), a **distributed trace** represents the full journey of a request across service boundaries. It is built from individual **spans** connected via **span context** (`parent` -> `id`).

Each span record in our model has five fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | `str` | Unique identifier for this span. |
| `parent` | `str \| None` | Parent span ID; `None` identifies the **root span**. |
| `service` | `str` | Service that executed the operation. |
| `duration_ms` | `float` | Time spent in this single span (milliseconds). |
| `error` | `bool` | Whether this span recorded an error. |

### Summarizing a Trace Safely

Three edge cases show up immediately in production telemetry pipelines:

1. **Empty traces**: If a query returns `[]`, calling `min()` crashes with `ValueError`. Return all zeros / `None` immediately.
2. **Out-of-order spans**: Network collectors flush child spans before the root span finishes. Never assume `spans[0]` is the root; scan for `s["parent"] is None`.
3. **Duration ties**: If two services tie on the highest single-span `duration_ms`, sort deterministically with:
   ```python
   slowest = min(spans, key=lambda s: (-s["duration_ms"], s["service"]))["service"]
   ```
   Because Python compares tuples element by element, negating `duration_ms` selects the maximum duration while keeping `service` sorted in ascending alphabetical order.

## 2. SLIs, SLOs, and Error Budgets

A **Service Level Indicator (SLI)** measures user-facing reliability over a window:

$$\text{SLI (\%)} = 100 \times \frac{\text{total\_req} - \text{bad\_req}}{\text{total\_req}}$$

A **Service Level Objective (SLO)** sets the target reliability—for example, `99.9%`. The gap between `100%` and the SLO is your **error budget**:

$$\text{allowed\_errors} = \text{total\_req} \times \left(1 - \frac{\text{slo\_pct}}{100}\right)$$

| SLO Target | Allowed Error Rate | Allowed Errors per 100,000 Requests |
| --- | ---: | ---: |
| `99.0%` | `1.000%` (`0.01`) | `1,000` |
| `99.9%` | `0.100%` (`0.001`) | `100` |
| `99.95%` | `0.050%` (`0.0005`) | `50` |
| `99.99%` | `0.010%` (`0.0001`) | `10` |

### Tracking Budget Consumption and Exhaustion

- **`consumed_pct`**: `round(100.0 * bad_req / allowed, 2)` (can exceed `100.0` once you overspend).
- **`remaining_errors`**: `round(allowed - bad_req, 2)` (negative means overspent).
- **`exhausted`**: `bad_req > allowed` (`True` only when strictly over budget).

Always validate inputs before dividing: `total_req <= 0`, `bad_req < 0`, `bad_req > total_req`, or `not (0 < slo_pct < 100)` must raise `ValueError`. Allowing `slo_pct = 100` makes `allowed == 0` and triggers a `ZeroDivisionError`.

## 3. Multi-Window Burn-Rate Alerting

Following the [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/), teams should avoid paging on raw threshold spikes and instead alert on **burn rate**—how quickly the current error rate consumes the error budget:

$$\text{burn\_rate} = \frac{\text{error\_rate}}{1 - \text{slo\_pct} / 100}$$

- A burn rate of **`1.0`** consumes 100% of the error budget over the full SLO window (for example, 30 days).
- A burn rate of **`14.4`** consumes **2%** of a 30-day budget in **1 hour** (or 100% in ~50 hours).

### Why Two Windows Are Better Than One

```text
Short Window (e.g. 5m)   Long Window (e.g. 1h)    Alert?   Reason
----------------------   ---------------------    ------   -------------------------------
>= threshold             < threshold              NO       Brief spike; likely transient
< threshold              >= threshold             NO       Already recovering from outage
< threshold              < threshold              NO       Healthy within budget pace
>= threshold             >= threshold             YES      Sustained fast budget burn!
```

Combining both checks with `and` prevents paging fatigue while still catching real outages within minutes.

## 4. Common Pitfalls

1. **Assuming `spans[0]` is the root**: Async ingestion regularly delivers child spans before the root span.
2. **Breaking ties with `max()` and `-duration_ms`**: Mixing `max()` with a negated key picks the *fastest* span! Use `min()` with `(-duration_ms, service)`.
3. **Allowing `slo_pct == 100` or `0`**: Causes division by zero or meaningless negative budgets.
4. **Clamping `remaining_errors` at `0`**: Hiding the overspend makes postmortems harder because teams cannot see *how far* past the budget the outage went.
5. **Using `or` in multi-window alerts**: Defeats the noise reduction of dual-window alerting.

## ポイント要約（日本語）

- **OpenTelemetry分散トレース**：複数サービスをまたぐリクエストは、親子関係（`parent` → `id`）を持つ **span（スパン）** の木構造として表現される。コレクタへの到着順は保証されないため、`parent is None` を走査して **root span** を探す。
- **最遅サービスの決定的な選択**：単一スパンの `duration_ms` が最大、同値なら `service` 名の昇順とするには `min(spans, key=lambda s: (-s["duration_ms"], s["service"]))` を使う。空リストでは早期リターンして `ValueError` を防ぐ。
- **SLI・SLO・エラーバジェット**：許容エラー数は `total_req * (1 - slo_pct / 100.0)` で算出する。消費率（`consumed_pct`）や残余エラー数（`remaining_errors`）は超過分もクランプせずにそのまま可視化し、`bad_req > allowed` で枯渇（`exhausted`）を判定する。
- **入力バリデーション**：`total_req <= 0`・`bad_req < 0`・`bad_req > total_req`・`0 < slo_pct < 100` 違反は必ず `ValueError` を送出し、ゼロ除算や不正な負のSLIを防ぐ。
- **マルチウィンドウ・バーンレートアラート**：`burn_rate = err_rate / (1 - slo_pct / 100.0)` を短期・長期の2つのウィンドウで評価し、**両方**が `threshold`（既定 `14.4`）以上になったときのみ発報（`and`）することで、一過性スパイクの誤報と検知遅延を同時に防ぐ。
