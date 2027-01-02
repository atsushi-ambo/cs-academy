# Terminal Lab: GPU Acceptance Gate, Xid Triage & Fleet KPI Analyzer

このラボは macOS / Linux のローカル Python だけで実行できます。検収レポートの評価、混在した Xid エラーの優先度トリアージ、そして運用 KPI（割当率・稼働率・グッドプット・平均 MTTR）の集計を動かして確認します。

## Step 1: 3 つの運用ツールを実行する

```sh
python3 - <<'EOF'
def evaluate_acceptance_gate(report, thresholds):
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
    if not xid_codes:
        return "healthy"
    codes = set(xid_codes)
    if codes & {48, 74, 79, 95}:
        return "rma_quarantine"
    if codes & {63, 64, 94}:
        return "drain_reset_retest"
    if codes & {13, 31, 43}:
        return "app_or_driver_check"
    return "manual_investigation"

def compute_fleet_ops_metrics(allocated_gpu_h, available_gpu_h, active_compute_h, goodput_h, mttr_mins):
    if available_gpu_h <= 0:
        raise ValueError("available_gpu_h must be > 0")
    alloc = round(100 * allocated_gpu_h / available_gpu_h, 1)
    util = 0.0 if allocated_gpu_h == 0 else round(100 * active_compute_h / allocated_gpu_h, 1)
    good = 0.0 if allocated_gpu_h == 0 else round(100 * goodput_h / allocated_gpu_h, 1)
    mttr = 0.0 if not mttr_mins else round(sum(mttr_mins) / len(mttr_mins), 1)
    return {
        "allocation_rate_pct": alloc,
        "utilization_pct": util,
        "goodput_pct": good,
        "mean_mttr_min": mttr,
    }

thresholds = {"max_temp_c": 85.0, "min_busbw_gbps": 300.0}
healthy = {
    "bom_ok": True, "dcgm_ok": True, "max_temp_c": 82.0,
    "uncorrectable_ecc": 0, "critical_xids": 0, "nccl_busbw_gbps": 345.0, "smoke_job_ok": True,
}
degraded = {
    "bom_ok": True, "dcgm_ok": False, "max_temp_c": 89.5,
    "uncorrectable_ecc": 1, "critical_xids": 0, "nccl_busbw_gbps": None, "smoke_job_ok": False,
}

print("healthy:", evaluate_acceptance_gate(healthy, thresholds))
print("degraded:", evaluate_acceptance_gate(degraded, thresholds))
for sample in [[], [13], [31, 64], [13, 64, 79], [999]]:
    print(f"xid {sample} -> {triage_xid_incident(sample)}")
print("kpi:", compute_fleet_ops_metrics(800, 1000, 620, 540, [45, 75, 30]))
EOF
```

Expected output:

```text
healthy: {'passed': True, 'reasons': []}
degraded: {'passed': False, 'reasons': ['dcgm_failed', 'over_temperature', 'ecc_uncorrectable', 'nccl_missing', 'smoke_job_failed']}
xid [] -> healthy
xid [13] -> app_or_driver_check
xid [31, 64] -> drain_reset_retest
xid [13, 64, 79] -> rma_quarantine
xid [999] -> manual_investigation
kpi: {'allocation_rate_pct': 80.0, 'utilization_pct': 77.5, 'goodput_pct': 67.5, 'mean_mttr_min': 50.0}
```

## Step 2: 週次改善シナリオを比較する

`goodput_h` が `540` のままの週と、検収ゲート強化＋即時隔離で `700` まで上がった週を比較してみてください。

```sh
python3 - <<'EOF'
for label, goodput_h, mttrs in [("before", 540, [90, 120, 60]), ("after", 700, [30, 45, 15])]:
    print(label, "goodput_pct=", round(100 * goodput_h / 800, 1), "mean_mttr_min=", round(sum(mttrs) / len(mttrs), 1))
EOF
```

## Step 3: 壊して観察する（Break and Observe）

1. Step 1 の `evaluate_acceptance_gate` で `if busbw is None:` のチェックを削除して `degraded` を流し、`TypeError` でクラッシュすることを確認する。
2. `triage_xid_incident` で `{63, 64, 94}` の判定ブロックを `{48, 74, 79, 95}` より上に移動し、`[13, 64, 79]` が誤って `drain_reset_retest` に格下げされる危険な挙動を観察する。
3. `compute_fleet_ops_metrics(0, 1000, 0, 0, [])` のゼロガードを外し、メンテナンス期間に `ZeroDivisionError` が起きることを確認する。

## Checklist

- [ ] `degraded` ノードで 5 件の理由コードが固定順に出力された。
- [ ] `[13, 64, 79]` が `rma_quarantine`、`[999]` が `manual_investigation` と判定された。
- [ ] `kpi` で `goodput_pct` が `67.5`、`mean_mttr_min` が `50.0` と計算された。
- [ ] 「壊して観察する」の 3 項目をすべて確認し、元に戻した。
