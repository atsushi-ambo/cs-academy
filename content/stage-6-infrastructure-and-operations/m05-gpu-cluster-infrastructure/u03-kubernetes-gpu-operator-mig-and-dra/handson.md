# Hands-on Lab: GPU Scheduling Cascade, MIG Packing & DRA Exploration

このラボでは、手元の macOS（または Linux）上で実際に動かせる検証と、実機 GPU クラスタでのみ実行可能な検証を明確に分けて確認します。

## 何がローカルで動き、何が実機必要か

| 検証項目 | ローカル (Mac / CPU のみ) | 実機 GPU クラスタが必要 |
| --- | --- | --- |
| Python による Pending 診断・MIG パッキング検証 | 実行可能 (`python3`) | 不要 |
| `kind` で GPU 要求 Pod が `Pending` になる実験 | 実行可能 (`kind` + `kubectl`) | 不要 |
| `kubectl explain resourceclaim` など DRA スキーマ確認 | 実行可能 (`kubectl`) | 不要 |
| NVIDIA GPU Operator / Device Plugin の実 GPU 登録 | 不可 | 必要 |
| 実 MIG パーティション作成・`nvidia-smi mig -lgi` | 不可 | 必要（対応 GPU） |
| DCGM Exporter による実温度・ECC/XID 取得 | 不可 | 必要 |

## Step 1: Python で Pending 診断と MIG パッキングを動かす

```sh
python3 - <<'EOF'
def diagnose_gpu_pod_pending(nodes, pod):
    def matches_toleration(taint, tol):
        eff = tol.get("effect", "")
        if eff and eff != taint.get("effect"):
            return False
        op = tol.get("operator", "Equal")
        t_key = tol.get("key", "")
        if op == "Exists":
            return t_key == "" or t_key == taint.get("key")
        return t_key == taint.get("key") and tol.get("value", "") == taint.get("value", "")

    ready = [n for n in nodes if n["ready"]]
    if not ready:
        return "NoReadyNodes"
    selector = pod["node_selector"]
    labeled = [n for n in ready if all(n["labels"].get(k) == v for k, v in selector.items())]
    if not labeled:
        return "LabelMismatch"
    tolerations = pod["tolerations"]
    untainted = [
        n for n in labeled
        if all(
            any(matches_toleration(t, tol) for tol in tolerations)
            for t in n["taints"] if t.get("effect") == "NoSchedule"
        )
    ]
    if not untainted:
        return "TaintMismatch"
    capable = [n for n in untainted if n["allocatable_gpus"] - n["allocated_gpus"] >= pod["gpu_request"]]
    if not capable:
        return "InsufficientGPU"
    return "Scheduled"

nodes = [
    {
        "name": "gpu-01",
        "ready": True,
        "allocatable_gpus": 8,
        "allocated_gpus": 6,
        "labels": {"gpu.model": "a100"},
        "taints": [{"key": "nvidia.com/gpu", "value": "present", "effect": "NoSchedule"}],
    }
]
pod = {
    "gpu_request": 2,
    "node_selector": {"gpu.model": "a100"},
    "tolerations": [{"key": "nvidia.com/gpu", "operator": "Exists", "value": "", "effect": "NoSchedule"}],
}
print("case 1:", diagnose_gpu_pod_pending(nodes, pod))
pod_big = {**pod, "gpu_request": 4}
print("case 2:", diagnose_gpu_pod_pending(nodes, pod_big))
pod_notol = {**pod, "tolerations": []}
print("case 3:", diagnose_gpu_pod_pending(nodes, pod_notol))
EOF
```

期待される出力:

```text
case 1: Scheduled
case 2: InsufficientGPU
case 3: TaintMismatch
```

## Step 2: （任意）ローカル `kind` で GPU 要求 Pod の `Pending` と DRA スキーマを確認

`kind` と `kubectl` が入っている場合は、CPU のみのローカルクラスタでも `nvidia.com/gpu` 要求がスケジューラに拒否される様子を再現できます。

```sh
# Pod が Insufficient nvidia.com/gpu で Pending になることを観察（apply 後 describe で確認）
kubectl apply -f - <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: gpu-pending-demo
spec:
  restartPolicy: Never
  containers:
  - name: app
    image: busybox:1.36
    command: ["sh", "-c", "sleep 30"]
    resources:
      limits:
        nvidia.com/gpu: "1"
EOF
kubectl describe pod gpu-pending-demo | tail -n 10

# DRA の API スキーマを確認（クラスタの Kubernetes バージョンに応じて利用可能）
kubectl explain resourceclaim.spec.devices
kubectl explain deviceclass.spec
```

確認後は `kubectl delete pod gpu-pending-demo` で片付けます。

## 壊して観察する

1. Step 1 の `diagnose_gpu_pod_pending` で、`labeled` と `untainted` のチェック順を入れ替えて `case 3`（`tolerations: []`, `gpu_request: 4`）を流してみましょう。本当は `TaintMismatch` なのに `InsufficientGPU` と誤診断されることを確認します。
2. `matches_toleration` の `Exists` 分岐を削除し、`operator: "Exists"` なのに `value` が比較されるように壊して、`case 1` が `TaintMismatch` になるのを観察します。
3. MIG パッキングスクリプト（`total_slices = 7`, `[("a", 4), ("b", 4), ("c", 3)]`）で `remaining >= need` を `remaining > need` に変え、ピッタリ収まる `"c"` が落ちることを確認します。

## チェックリスト

- [ ] Step 1 で `Scheduled`, `InsufficientGPU`, `TaintMismatch` の 3 ケースを再現した
- [ ] ローカルで試せる範囲（`kind` / `kubectl explain` / Python）と実 GPU クラスタが必要な範囲を区別できる
- [ ] 「壊して観察する」の 3 パターンでなぜそのバグが危険か説明できる
