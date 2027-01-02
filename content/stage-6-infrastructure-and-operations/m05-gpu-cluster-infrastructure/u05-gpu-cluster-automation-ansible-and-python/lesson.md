# GPU Cluster Automation: Idempotent Ansible, Serial Rollouts, and Python Ops

GPU クラスター運用では、「1台で動く手順」をそのまま 100 台・1,000 台に流した瞬間に事故が起きます。ドライバ更新、DCGM エクスポータ設定、カーネルパラメータ調整、スケジューラへの投入・ドレインといった日常運用を、**安全に再実行でき、影響範囲を制御できる自動化（Automation）** へ落とし込むのがこのユニットの目的です。

公式リファレンスである [Ansible Check Mode / Diff Mode](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)、[Slurm GRES](https://slurm.schedmd.com/gres.html)、[Kueue Overview](https://kueue.sigs.k8s.io/docs/overview/) の概念を軸に、実務で繰り返し使う 3 つの設計パターンを Python 実装とともに学びます。

---

## 1. Idempotency（冪等性）と `--check --diff` による安全な構成収束

**Idempotency（冪等性）** とは、「同じ操作を 1 回実行しても 2 回・10 回実行しても、最終状態がまったく同じになる性質」です。GPU ノード運用で冪等性が不可欠な理由は次の通りです。

- 途中でネットワーク瞬断やノード再起動が起きても、同じ Playbook を最初から安全に再実行できる。
- すでに望ましい状態（`desired_state`）に収束しているノードには変更が入らないため、稼働中の学習ジョブを不要に止めない。
- 構成ドリフト（**configuration drift**）を定期実行のドライランで早期検知できる。

```text
  desired_state (Git / Inventory)
            |
            v
   +-----------------+      changed == False
   |  Compare State  | -------------------------> Skip (No-op, safe)
   |  (--check/diff) |
   +-----------------+
            | changed == True
            v
   Review exact key diffs  --->  Apply in canary wave  --->  Verify health
```

### Ansible のチェックモード・差分モード

Ansible では次の 2 フラグを組み合わせることで、実機を変更する前に差分を確認できます。

```sh
ansible-playbook -i inventory.ini site.yml --check --diff
```

- `--check`（**check mode**）：タスクをシミュレートし、`ok` / `changed` を報告するだけで実機を書き換えない。
- `--diff`（**diff mode**）：ファイルやテンプレートの変更前（`---`）と変更後（`+++`）を具体的に表示する。

> **落とし穴**：`shell` や `command` モジュールを乱用すると、Ansible は冪等性を判定できず毎回 `changed` を返したり、チェックモードでスキップされたりします。`copy`・`template`・`lineinfile`・`systemd` のような宣言的モジュールを優先し、やむを得ず `command` を使う場合は `creates:` / `changed_when:` を明示します。

### Python での差分判定（`check_idempotent_convergence`）

実務では Ansible だけでなく、BMC/Redfish や `nvidia-smi`、Prometheus API から取得した **現在状態（`current_state`）** を、**望ましい状態（`desired_state`）** と突き合わせる Python スクリプトをよく書きます。

設計上の 3 つの原則は次の通りです。

1. **決定論的な出力**：`sorted(desired_state)` の順で差分リストを作ることで、CI ログやレビューコメントで毎回同じ順番に並ぶ。
2. **入力の非破壊（Non-mutation）**：`dict(current_state)` でコピーを作ってから `update(desired_state)` を適用する。ドライラン中に元の `current_state` が書き換わるとロールバック判断が壊れる。
3. **未管理キーの保持**：`current_state` にあるが `desired_state` に含まれないメタデータ（ラック番号やシリアルなど）は消さずに残す。

```text
current_state = {"driver": "535.129", "dcgm": "running", "rack": "R04"}
desired_state = {"driver": "550.90",  "dcgm": "running", "persistence": "enabled"}

changes (sorted by key):
  - {"key": "driver",      "from": "535.129", "to": "550.90"}
  - {"key": "persistence", "from": None,      "to": "enabled"}

next_state:
  {"driver": "550.90", "dcgm": "running", "rack": "R04", "persistence": "enabled"}
```

---

## 2. Canary（カナリア展開）と Serial Rollout で Blast Radius を抑える

どれほど丁寧にレビューした変更でも、特定ファームウェア世代や PCIe トポロジでだけ踏み抜く不具合は起こります。全ノードへ一斉展開（All-at-once）すると、1 つのバグがクラスター全体を停止させてしまいます。

Ansible の `serial:` を使うと、インベントリを小さな波（**serial batch**）に分けて段階展開できます。

```yaml
- name: Update GPU node configuration safely
  hosts: gpu_nodes
  serial:
    - 1      # Wave 1: canary node
    - 2      # Wave 2: small ring
    - 4      # Wave 3+: repeat last batch size
  max_fail_percentage: 0
```

```text
Inventory: [g01, g02, g03, g04, g05, g06, g07]
batch_sizes = [1, 2]   (不足分は末尾の 2 を繰り返す)

Wave 1: [g01]       -> OK          -> 次へ
Wave 2: [g02, g03]  -> g03 FAILED! -> halted = True (即停止!)
Wave 3: [g04, g05]  -> SKIPPED (影響なし)
Wave 4: [g06, g07]  -> SKIPPED (影響なし)
```

### このユニットの `plan_canary_rollout` の仕様

- `batch_sizes` が空、または 0 以下の値を含む場合は即座に `ValueError` を送出する（無限ループや不正設定を防止）。
- `batch_sizes` より波が多い場合は、最後の要素 `batch_sizes[-1]` を繰り返して全ホストを波に分割する。
- 各波を順番に実行し、その波に 1 台でも `failed_hosts` が含まれていたら、その波の `succeeded` / `failed` を記録したうえで `halted = True` にし、**後続の波をすべて `skipped` に入れる**。

> **実務の運用改善ヒント**：ロールアウトの停止条件（ゲート）は「Ansible が終了コード 0 を返したか」だけでは不十分です。各波の完了後に **health check（DCGM diag / GPU 認識数 / NCCL smoke test / ノード Ready 復帰）** を挟み、1 つでも落ちたら自動停止する設計にすることで **blast radius（影響範囲）** を最小化できます。

---

## 3. Gang Scheduling（Slurm GRES / Kueue）と Head-of-Line Blocking

一般的な Web アプリなら「10 個中 6 個の Pod だけ先に起動」してもサービスは動きます。しかし分散 AI 学習ジョブは **8 GPU 全部が同時に揃わないと集団通信（AllReduce など）を始められません**。6 GPU だけ確保したまま残り 2 GPU を待ち続けると、高価な GPU が遊んだままデッドロックします。

そこで GPU クラスターでは **gang scheduling（ギャングスケジューリング：全か無かの同時割当）** を使います。

- **Slurm GRES（Generic Resource）**：`#SBATCH --gres=gpu:8` のように必要な GPU 数を宣言し、ノード単位の汎用リソースとトポロジ制約を満たしたときだけジョブを開始する。
- **Kueue（Kubernetes）**：`ClusterQueue` / `LocalQueue` でワークロードをキューイングし、全 Pod 分のクォータが揃ったときだけ **Admit（実行許可）** する。必要に応じて低優先度ジョブを退避させる **preemption（プリエンプション）** と組み合わせる。

```text
Available GPUs = 10

Priority-sorted queue (priority desc, id asc):
  1. train-xl  (prio=20, gpus=16)  -> 16 > 10  --> QUEUED (skip!)
  2. train-m   (prio=15, gpus=8)   ->  8 <= 10 --> SCHEDULED (remaining = 2)
  3. eval-s    (prio=10, gpus=4)   ->  4 > 2   --> QUEUED (skip!)
  4. debug-xs  (prio=1,  gpus=2)   ->  2 <= 2  --> SCHEDULED (remaining = 0)
```

先頭の大きな `train-xl` が空くのをひたすら待つと、後ろの `train-m` や `debug-xs` まで詰まる **head-of-line blocking（先頭ブロッキング）** が起きます。`gang_schedule_jobs` が採用する **priority-ordered skip-to-fit** 戦略は、

1. `priority` 降順、同率は `id` 昇順で並べる（`key=lambda job: (-job["priority"], job["id"])`）。
2. 各ジョブについて `job["gpus"] <= remaining` なら全 GPU を一括で引いて `scheduled` へ追加。
3. 足りなければ `remaining` を減らさずに `queued` へ送り、次のジョブへ進む。

> **実務のトレードオフ**：Skip-to-fit を無制限に許すと、大規模ジョブが永遠に後回しになる **starvation（飢餓状態）** が起きます。本番の Slurm や Kueue では、バックフィル予約ウィンドウ（reservation）や待機時間に応じた **aging（優先度引き上げ）** を組み合わせて、稼働率と大規模ジョブの待ち時間を両立させます。

---

## 4. よくある失敗パターン（Common Mistakes）

| 失敗パターン | 起きること | 対策 |
| --- | --- | --- |
| `batch_sizes` に `0` や空リストを許す | 無限ループや `IndexError` が発生 | 関数先頭で `ValueError` を送出 |
| `halted = True` を立てたのに `break`/`continue` を忘れる | 障害後も残りの波が更新され被害拡大 | 波ループ先頭で `if halted:` を判定 |
| `current_state` を直接書き換える | ドライランなのに元データが汚染される | `dict(current_state)` をコピーして更新 |
| `sorted(..., key=lambda j: (j["priority"], j["id"]), reverse=True)` | 同優先度の `id` まで逆順になる | `key=lambda j: (-j["priority"], j["id"])` を使う |
| 大きなジョブが入らないときにそこで打ち切る | 小さなジョブが詰まり GPU が遊休化 | Skip-to-fit で後続を確認し、本番では aging も併用 |

---

## ポイント要約（まとめ）

- **Idempotency + `--check --diff`**：変更前に差分を可視化し、収束済みノードを触らないことが大規模 GPU 運用の基本。
- **Canary / Serial Rollout**：`batch_sizes` を小さく始め、1 台でも失敗した波で即停止して `skipped` を保護する。
- **Python 運用スクリプトの原則**：差分キーをソートし、入力辞書を破壊せず、未管理キーを維持する。
- **Gang Scheduling**：Slurm GRES / Kueue と同じく「全 GPU を同時確保するか、待機させるか」を守りつつ、skip-to-fit で先頭ブロッキングを緩和する。
- **継続的改善**：自動化スクリプトのユニットテストを CI で回し、ロールアウト後のヘルスチェックと組み合わせて人手ミスを仕組みで防ぐ。
