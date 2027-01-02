# Hands-on Lab: Control Plane, Reconciliation, Scheduler, and Pod Diagnostics

このラボでは、macOS（Apple Silicon / Intel）または Linux ターミナル上で Python 3 を使い、Kubernetes の **reconciliation loop**・**scheduler**・**Pod 状態診断** を手元で動かして観察します。`kind` と `kubectl` が入っている場合は、実クラスタのコンポーネント配置もあわせて確認できます。

## Step 1: Python シミュレータで3つのコア制御を動かす

外部ツール不要で確実に再現できる手順です。

```sh
python3 - <<'EOF'
def reconcile_replicas(desired, pods):
    if desired < 0:
        raise ValueError("desired must be non-negative")
    active = [p for p in pods if p["status"] in ("Running", "Pending")]
    if len(active) < desired:
        return {"create": desired - len(active), "delete": []}
    if len(active) == desired:
        return {"create": 0, "delete": []}
    excess = len(active) - desired
    ordered = sorted(
        sorted(active, key=lambda p: p["name"], reverse=True),
        key=lambda p: 0 if p["status"] == "Pending" else 1,
    )
    return {"create": 0, "delete": [p["name"] for p in ordered[:excess]]}

def schedule_pod(nodes, pod_req):
    candidates = [
        n for n in nodes
        if n["ready"]
        and n["free_cpu"] >= pod_req["cpu"]
        and n["free_mem_gb"] >= pod_req["mem_gb"]
    ]
    if not candidates:
        return None
    best = min(
        candidates,
        key=lambda n: (
            -(n["free_cpu"] - pod_req["cpu"]),
            -(n["free_mem_gb"] - pod_req["mem_gb"]),
            n["name"],
        ),
    )
    return best["name"]

def diagnose_pod_state(status):
    if not status["scheduled"]:
        return "Pending"
    if status["waiting_reason"] in ("ImagePullBackOff", "ErrImagePull"):
        return "ImagePullBackOff"
    if status["oom_killed"] or status["exit_code"] == 137:
        return "OOMKilled"
    if status["waiting_reason"] == "CrashLoopBackOff" or (
        status["exit_code"] is not None and status["exit_code"] != 0
    ):
        return "CrashLoopBackOff"
    if status["ready"]:
        return "Healthy"
    return "Pending"

pods = [
    {"name": "web-a", "status": "Running"},
    {"name": "web-c", "status": "Running"},
    {"name": "web-b", "status": "Pending"},
    {"name": "web-z", "status": "Failed"},
]
print("scale up  (5):", reconcile_replicas(5, pods))
print("scale down(2):", reconcile_replicas(2, pods))

nodes = [
    {"name": "node-1", "ready": False, "free_cpu": 16, "free_mem_gb": 64},
    {"name": "node-2", "ready": True, "free_cpu": 4, "free_mem_gb": 8},
    {"name": "node-3", "ready": True, "free_cpu": 4, "free_mem_gb": 12},
]
print("scheduled    :", schedule_pod(nodes, {"cpu": 2, "mem_gb": 4}))

print("diag oom     :", diagnose_pod_state({
    "scheduled": True, "waiting_reason": "CrashLoopBackOff",
    "oom_killed": False, "exit_code": 137, "ready": False,
}))
EOF
```

期待される出力:

```text
scale up  (5): {'create': 2, 'delete': []}
scale down(2): {'create': 0, 'delete': ['web-b']}
scheduled    : node-3
diag oom     : OOMKilled
```

## Step 2: （任意）kind + kubectl で実クラスタの Control Plane を確認する

Docker と `kind` / `kubectl` が使える環境では、実際のシステム Pod とノード情報を観察できます。

```sh
kind create cluster --name k8s-arch-lab
kubectl get nodes -o wide
kubectl get pods -n kube-system -o wide
kind delete cluster --name k8s-arch-lab
```

`kube-system` 内に `kube-apiserver`、`etcd`、`kube-scheduler`、`kube-controller-manager`、`kube-proxy` などが並んでいること、`kind` コンテナが Control Plane と Worker の役割を兼ねていることを確認してください。

## 壊して観察する

1. **Terminating を誤ってアクティブ扱いする**: Step 1 の `("Running", "Pending")` に `"Terminating"` を追加し、`pods` に `{"name": "web-t", "status": "Terminating"}` を足して実行してください。`scale up (5)` の `create` が **1つ減ってしまう（補充が遅れる）** ことを確認します。
2. **NotReady フィルタを外す**: `schedule_pod` から `n["ready"] and` を削除して実行してください。停止中の `node-1` が選ばれてしまう危険性を観察します。
3. **診断優先順位を逆転させる**: `diagnose_pod_state` で `CrashLoopBackOff` の判定を `OOMKilled` の判定より上に移動してください。`exit_code=137` の障害が `CrashLoopBackOff` と表示され、メモリ不足の根本原因が隠れてしまうことを確認します。

## チェックリスト

- [ ] `scale up (5)` で `create: 2`、`scale down (2)` で `web-b`（Pending）が削除対象になった。
- [ ] `schedule_pod` が `node-1`（NotReady）を避けて `node-3` を選んだ。
- [ ] `diagnose_pod_state` が `exit_code: 137` を `OOMKilled` と診断した。
- [ ] 「壊して観察する」の3ケースを試し、それぞれの運用上の影響を説明できる。
