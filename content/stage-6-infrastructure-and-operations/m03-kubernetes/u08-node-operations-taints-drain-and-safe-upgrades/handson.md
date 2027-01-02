# Hands-on Lab: Taints, PDB Eviction, and Safe Rolling Node Upgrades

このラボでは、macOS または Linux のターミナルで Python 3 を使って **taint / toleration 判定**・**PDB 退避判定**・**ローリングノードアップグレード計画** を検証します。`kind` と `kubectl` がある場合は、実際に `cordon` / `taint` / `drain` / `uncordon` を操作して挙動も確かめられます。

## Step 1: Python シミュレータで3つの運用ガードレールを検証する

```sh
python3 - <<'EOF'
def can_schedule_with_taints(node_taints, pod_tolerations):
    blocking = [t for t in node_taints if t["effect"] in ("NoSchedule", "NoExecute")]
    for taint in blocking:
        matched = False
        for tol in pod_tolerations:
            tol_effect = tol.get("effect", "")
            if tol_effect != "" and tol_effect != taint["effect"]:
                continue
            tol_key = tol.get("key", "")
            tol_op = tol.get("operator", "Equal")
            if tol_op == "Exists":
                if tol_key == "" or tol_key == taint["key"]:
                    matched = True
                    break
            elif tol_key == taint["key"] and tol.get("value", "") == taint.get("value", ""):
                matched = True
                break
        if not matched:
            return False
    return True

def can_evict_under_pdb(ready_pods, min_available, evicting_count):
    if ready_pods < 0 or min_available < 0 or evicting_count < 0:
        raise ValueError("counts must be non-negative")
    return ready_pods - evicting_count >= min_available

def plan_rolling_node_upgrade(nodes, gate_results):
    upgraded = []
    failed_node = None
    untouched = []
    for idx, node in enumerate(nodes):
        if gate_results.get(node, False):
            upgraded.append(node)
        else:
            failed_node = node
            untouched = list(nodes[idx + 1:])
            break
    return {"upgraded": upgraded, "failed_node": failed_node, "untouched": untouched}

taints = [
    {"key": "dedicated", "value": "gpu", "effect": "NoSchedule"},
    {"key": "soft", "value": "true", "effect": "PreferNoSchedule"},
]
tol_gpu = [{"key": "dedicated", "operator": "Exists", "value": "", "effect": "NoSchedule"}]
print("gpu match       :", can_schedule_with_taints(taints, tol_gpu))
print("no toleration   :", can_schedule_with_taints(taints, []))
print("pdb (3, 2, 1)   :", can_evict_under_pdb(3, 2, 1))
print("pdb (3, 2, 2)   :", can_evict_under_pdb(3, 2, 2))
print("rolling upgrade :", plan_rolling_node_upgrade(
    ["node-1", "node-2", "node-3"],
    {"node-1": True, "node-2": False, "node-3": True},
))
EOF
```

期待される出力:

```text
gpu match       : True
no toleration   : False
pdb (3, 2, 1)   : True
pdb (3, 2, 2)   : False
rolling upgrade : {'upgraded': ['node-1'], 'failed_node': 'node-2', 'untouched': ['node-3']}
```

## Step 2: （任意）kind + kubectl で taint / cordon / drain / uncordon を試す

```sh
kind create cluster --name k8s-nodeops-lab
NODE=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')
kubectl taint nodes "$NODE" maintenance=true:NoSchedule
kubectl describe node "$NODE" | grep -A 2 Taints
kubectl taint nodes "$NODE" maintenance=true:NoSchedule-
kubectl cordon "$NODE"
kubectl get nodes
kubectl uncordon "$NODE"
kind delete cluster --name k8s-nodeops-lab
```

末尾に `-` を付けると taint を削除できること、`cordon` 後に `SchedulingDisabled` が表示され、`uncordon` で解消されることを確認してください。

## 壊して観察する

1. **ゲート失敗時の `break` を消す**: Step 1 の `plan_rolling_node_upgrade` から `break` 行を削除して再実行してください。`node-2` が失敗したのに `node-3` まで `upgraded` と `untouched` の**両方**に入ってしまい、本番では全ノードへ障害が波及することを観察します。
2. **PDB の境界条件を `>` に変える**: `>=` を `>` に変更し、`can_evict_under_pdb(3, 2, 1)` を実行してください。本来安全に退避できる `3 - 1 = 2` まで拒否され、メンテナンスが進まなくなることを確認します。
3. **`PreferNoSchedule` をハードブロック扱いする**: `("NoSchedule", "NoExecute")` に `"PreferNoSchedule"` を足してください。ソフトな優先設定だけのノードにも Pod が配置不可になり、クラスタ資源が無駄になることを観察します。

## チェックリスト

- [ ] `gpu match` が `True`、`no toleration` が `False` になった。
- [ ] `pdb (3, 2, 1)` が `True`、`pdb (3, 2, 2)` が `False` になった。
- [ ] `rolling upgrade` が `node-2` で停止し、`node-3` が `untouched` に入った。
- [ ] 「壊して観察する」の3ケースを試し、それぞれの影響範囲を説明できる。
