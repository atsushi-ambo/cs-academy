# Terminal Lab: Local Ansible Check/Diff & GPU Rollout Simulator

このラボは macOS / Linux のローカル環境（localhost）だけで完結します。実 GPU サーバーがなくても、`ansible-playbook --check --diff` の冪等性確認と、Python によるカナリア展開・ギャングスケジューリングのシミュレーションを体験できます。

## Step 1: Python で差分判定・カナリア展開・ギャングスケジューリングを実行する

```sh
python3 - <<'EOF'
def check_idempotent_convergence(current_state, desired_state):
    changes = [
        {"key": k, "from": current_state.get(k), "to": desired_state[k]}
        for k in sorted(desired_state)
        if k not in current_state or current_state[k] != desired_state[k]
    ]
    next_state = dict(current_state)
    next_state.update(desired_state)
    return {"changed": bool(changes), "changes": changes, "next_state": next_state}

def plan_canary_rollout(hosts, batch_sizes, failed_hosts):
    if not batch_sizes or any(s <= 0 for s in batch_sizes):
        raise ValueError("batch_sizes must be non-empty positive ints")
    failed_set = set(failed_hosts)
    succeeded, failed, skipped, halted = [], [], [], False
    idx = wave_no = 0
    while idx < len(hosts):
        size = batch_sizes[wave_no] if wave_no < len(batch_sizes) else batch_sizes[-1]
        wave = hosts[idx:idx + size]
        idx += size
        wave_no += 1
        if halted:
            skipped.extend(wave)
            continue
        wave_failed = [h for h in wave if h in failed_set]
        succeeded.extend(h for h in wave if h not in failed_set)
        if wave_failed:
            failed.extend(wave_failed)
            halted = True
    return {"succeeded": succeeded, "failed": failed, "skipped": skipped, "halted": halted}

def gang_schedule_jobs(available_gpus, jobs):
    ordered = sorted(jobs, key=lambda j: (-j["priority"], j["id"]))
    remaining, scheduled, queued = available_gpus, [], []
    for job in ordered:
        if job["gpus"] <= remaining:
            remaining -= job["gpus"]
            scheduled.append(job["id"])
        else:
            queued.append(job["id"])
    return {"scheduled": scheduled, "queued": queued, "free_gpus": remaining}

print("convergence:", check_idempotent_convergence(
    {"driver": "535.129", "dcgm": "running"},
    {"driver": "550.90", "dcgm": "running", "persistence": "enabled"},
))
print("rollout:", plan_canary_rollout(["g01", "g02", "g03", "g04", "g05"], [1, 2], ["g03"]))
print("gang:", gang_schedule_jobs(10, [
    {"id": "train-xl", "priority": 20, "gpus": 16},
    {"id": "train-m", "priority": 15, "gpus": 8},
    {"id": "eval-s", "priority": 10, "gpus": 4},
    {"id": "debug-xs", "priority": 1, "gpus": 2},
]))
EOF
```

Expected output:

```text
convergence: {'changed': True, 'changes': [{'key': 'driver', 'from': '535.129', 'to': '550.90'}, {'key': 'persistence', 'from': None, 'to': 'enabled'}], 'next_state': {'driver': '550.90', 'dcgm': 'running', 'persistence': 'enabled'}}
rollout: {'succeeded': ['g01', 'g02'], 'failed': ['g03'], 'skipped': ['g04', 'g05'], 'halted': True}
gang: {'scheduled': ['train-m', 'debug-xs'], 'queued': ['train-xl', 'eval-s'], 'free_gpus': 0}
```

## Step 2: Ansible `--check --diff` を localhost で確認する（任意・導入済み環境）

`ansible-playbook` がインストールされている場合は、`/tmp` に最小 Playbook を作って **1回目のドライラン（`changed=1`）→ 実適用（`changed=1`）→ 2回目のドライラン（`changed=0`）** を確認します。

```sh
command -v ansible-playbook && cat <<'EOF' > /tmp/gpu_node_cfg.yml
- name: Local idempotency check
  hosts: localhost
  connection: local
  gather_facts: false
  tasks:
    - name: Write desired GPU node settings file
      ansible.builtin.copy:
        dest: /tmp/gpu_node_desired.conf
        content: |
          persistence_mode=enabled
          dcgm_port=9400
        mode: '0644'
EOF
command -v ansible-playbook && ansible-playbook /tmp/gpu_node_cfg.yml --check --diff
command -v ansible-playbook && ansible-playbook /tmp/gpu_node_cfg.yml --diff
command -v ansible-playbook && ansible-playbook /tmp/gpu_node_cfg.yml --check --diff
rm -f /tmp/gpu_node_cfg.yml /tmp/gpu_node_desired.conf
```

> `ansible-playbook` が未導入の場合は、Step 1 で `next_state` をそのまま 2 回目の `current_state` として `check_idempotent_convergence` に渡し、`changed: False`・`changes: []` になることを確認してください。

## Step 3: 壊して観察する（Break and Observe）

1. Step 1 の `plan_canary_rollout` で `batch_sizes` を `[]` または `[1, 0]` に変えて再実行し、`ValueError` が発生することを確認する。
2. `if halted: skipped.extend(wave); continue` の 3 行を一時的にコメントアウトし、`g03` が失敗しても `g04`・`g05` が `succeeded` に混入してしまう事故を観察する。
3. `gang_schedule_jobs` のソートキーを `key=lambda j: (j["priority"], j["id"]), reverse=True` に変え、同じ優先度のジョブを追加して `id` の並び順が逆転するのを観察する。

## Checklist

- [ ] `convergence` で `changes` がキー昇順（`driver` → `persistence`）に出力された。
- [ ] `rollout` で `g03` 失敗後に `g04`, `g05` が `skipped` に入った。
- [ ] `gang` で `train-m` と `debug-xs` が割り当てられ、`free_gpus` が `0` になった。
- [ ] 「壊して観察する」の 3 項目をすべて確認し、元に戻した。
