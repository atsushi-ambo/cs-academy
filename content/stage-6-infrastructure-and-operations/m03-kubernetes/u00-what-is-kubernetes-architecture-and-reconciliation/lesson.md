# What is Kubernetes? Control Plane, Worker Nodes, and Reconciliation

これまで単体のコンテナを動かしてきた人にとって、最初に押さえるべき問いは **「そもそも Kubernetes は何を自動化しているのか？」** です。
答えを一言で言えば、**宣言した「あるべき状態（desired state）」に「実際の状態（actual state）」を合わせ続ける仕組み（reconciliation loop）** をクラスタ全体で実行し続けるオーケストレーターです。

## なぜ手動運用ではなく宣言的制御なのか

1台のサーバで1つのコンテナを動かすだけなら、`docker run` や簡単なシェルスクリプトで足ります。
しかし本番環境では、次のような事象が毎日起きます。

- プロセスがメモリ不足（OOM）で落ちる
- サーバ（ノード）がハードウェア障害やメンテナンスで停止する
- アクセス急増でコンテナを3台から10台へ増やしたい
- 設定変更を無停止で少しずつ入れ替えたい

「もし落ちたら再起動スクリプトを叩く」という手続き型（imperative）の運用は、規模が増えるほど破綻します。Kubernetes では **「Web アプリを常に3レプリカ動かし、各コンテナに CPU とメモリをこれだけ割り当てる」** という **desired state** を宣言し、あとはクラスタ内のコントローラに自律的な修復（self-healing）を任せます。

## クラスタ全体像: Control Plane と Worker Node

Kubernetes クラスタは大きく **Control Plane（管理側）** と **Worker Node（実行側）** の2層に分かれます。

```text
+-------------------------------------------------------------------+
|                          Control Plane                            |
|                                                                   |
|   kubectl / CI ---> [ kube-apiserver ] <------> [ etcd ]          |
|                        ^          ^                               |
|                        |          |                               |
|          [ kube-scheduler ]   [ kube-controller-manager ]         |
+------------------------|----------|-------------------------------+
                         | watch / update (HTTPS)
                         v
+------------------------+---+   +------------------------+---------+
|       Worker Node A        |   |       Worker Node B              |
|  [ kubelet ]  [kube-proxy] |   |  [ kubelet ]  [kube-proxy]       |
|  [ container runtime ]     |   |  [ container runtime ]           |
|   +--------+  +--------+   |   |   +--------+                     |
|   | Pod 1  |  | Pod 2  |   |   |   | Pod 3  |                     |
|   +--------+  +--------+   |   |   +--------+                     |
+----------------------------+   +----------------------------------+
```

それぞれの役割は明確に分かれています。

| コンポーネント | 層 | 主な役割 |
| --- | --- | --- |
| `kube-apiserver` | Control Plane | クラスタ操作の唯一の窓口。認証・認可・バリデーションを行い、他の部品はすべてここ経由で会話する |
| `etcd` | Control Plane | クラスタの設定と状態（desired state / actual state）を永続化する分散キーバリューストア |
| `kube-scheduler` | Control Plane | まだノードが決まっていない Pod に対し、条件に合う Worker Node を選んで割り当てる |
| `kube-controller-manager` | Control Plane | レプリカ数維持などの **reconciliation loop** を回し、差分を埋める API リクエストを送る |
| `kubelet` | Worker Node | 自ノードの Pod 仕様を受け取り、コンテナを起動・監視し、状態を API server へ報告する |
| `container runtime` | Worker Node | containerd など、実際にイメージを pull してコンテナプロセスを実行する |
| `kube-proxy` | Worker Node | Service の仮想 IP から実 Pod への転送ルールを維持する |

> **現場のポイント**: `etcd` や `kube-scheduler`、`kubelet` が互いに直接会話することはありません。すべてが `kube-apiserver` を中心に **watch（監視）と update（更新）** を行うことで、一部の部品が一時停止しても整合性を保てる設計になっています。

## Reconciliation Loop（差分調整ループ）の仕組み

コントローラが繰り返す処理は、とてもシンプルな3ステップです。

```text
   +-----------+       +-----------------+       +-------------+
   |  Observe  | ----> |      Diff       | ----> |     Act     |
   | actual を |       | desired との差  |       | 作成 / 削除 |
   | 観測する  |       | を計算する      |       | を依頼する  |
   +-----------+       +-----------------+       +-------------+
         ^                                               |
         +------------------- repeat --------------------+
```

たとえば `desired = 3` のとき、現在の Pod 一覧が次のようになっているとします。

- `web-a`: `Running`（アクティブ）
- `web-b`: `Pending`（起動待ち＝アクティブとして数える）
- `web-c`: `Failed`（失敗終了＝数えない）
- `web-d`: `Terminating`（終了処理中＝数えない）

アクティブな Pod は `web-a` と `web-b` の **2つ** です。`Terminating` や `Failed` をアクティブに数えてしまうと、新しい代替 Pod の作成が遅れてしまいます。したがってコントローラは `create = 3 - 2 = 1` と判断します。

逆にスケールダウンで `active > desired` になった場合は、**すでに稼働してトラフィックを捌いている `Running` Pod を守る** ため、`Pending` Pod を優先的に削除対象にします。本ユニットの演習関数 `reconcile_replicas(desired, pods)` では、次の決定的なルールで削除対象を選びます。

1. `desired < 0` なら `ValueError` を送出する。
2. `status in ("Running", "Pending")` のみをアクティブとして数える。
3. `active < desired` なら `{"create": desired - active, "delete": []}` を返す。
4. `active > desired` なら **`Pending` 優先**、同じステータス内では **`name` の辞書順で大きい順** に `active - desired` 件を選び、`{"create": 0, "delete": [...]}` を返す。

## Scheduler の2段階: Filter と Score

`kube-scheduler` は新しく作られた Pod を見つけると、次の2段階で配置先ノードを決定します。

1. **Filtering（絞り込み）**: 実行条件を満たさないノードを除外する。
   - `ready` が `False`（NotReady）のノード
   - `free_cpu < pod_req["cpu"]` または `free_mem_gb < pod_req["mem_gb"]` のノード
2. **Scoring（採点）**: 残った候補の中から最も適したノードを1つ選ぶ。
   - 本ユニットの `schedule_pod(nodes, pod_req)` では、空き余裕 `(free_cpu - cpu, free_mem_gb - mem_gb)` が **最大** のノードを選び、同点なら `name` の辞書順が **最小** のノードを選びます。
   - 候補が1台もなければ `None` を返します（実際の Kubernetes では Pod が `Pending` のまま `FailedScheduling` イベントを出します）。

この「余裕の大きいノードへ分散させる」考え方は、実際のスケジューラにおける **LeastAllocated**（負荷分散）ポリシーとよく似ています。

## 障害切り分けの基本: Pod 状態の決定的分類

オンコールで Pod が正常に動いていないとき、表面の症状だけでなく **ライフサイクルの上流から順に** 確認すると原因を素早く特定できます。

```text
scheduled=False  --->  Pending             (ノード未割当・容量不足など)
      |
      v (True)
ImagePullBackOff --->  ImagePullBackOff    (タグ誤り・認証失敗・レジストリ障害)
ErrImagePull
      |
      v
oom_killed=True  --->  OOMKilled           (メモリ上限超過、SIGKILL 128+9=137)
exit_code == 137
      |
      v
CrashLoopBackOff --->  CrashLoopBackOff    (アプリ起動エラー・設定ミス・例外終了)
exit_code != 0
      |
      v
ready=True       --->  Healthy             (正常稼働・トラフィック受入可)
      |
      v (else)
                 --->  Pending             (起動中・Readiness待ち)
```

特に重要なのは **`CrashLoopBackOff` と `OOMKilled` の優先順位** です。コンテナがメモリ不足で落とされ続けると、表示上の `waiting_reason` は `CrashLoopBackOff` になることがあります。そのとき `exit_code == 137` や `oom_killed == True` を先に見ておけば、「アプリコードのバグ」と誤診せず「メモリ request/limit と使用量の調査」へ直行できます。

## よくある勘違い・運用上の落とし穴

1. **`Terminating` をアクティブ数に含めてしまう**: 終了処理中の Pod をカウントすると、代替 Pod の起動が遅延して可用性が下がります。
2. **`NotReady` ノードの空き容量を見てしまう**: 障害ノードはどれだけ空き CPU があってもフィルタ段階で必ず除外する必要があります。
3. **`CrashLoopBackOff` を原因だと思ってしまう**: `CrashLoopBackOff` は「何度も落ちたので再起動間隔を伸ばしている状態」です。直前コンテナの `exit_code`（特に `137`）やログを確認して初めて原因が分かります。
4. **Control Plane 障害＝即アプリ全停止と誤解する**: `kube-apiserver` が一時的に止まっても、既存の Worker Node 上のコンテナは動き続けます。ただし新規スケジュールや自己修復（reconciliation）は止まります。

## まとめ

- Kubernetes は **Control Plane**（頭脳）と **Worker Node**（実行基盤）に分かれ、すべてのやり取りは `kube-apiserver` と `etcd` を中心に進む。
- コントローラは **Observe → Diff → Act** の reconciliation loop で、実際の状態を宣言された状態へ近づけ続ける。
- スケジューラは **Filter（実行可否）→ Score（最適化・タイブレーク）** の2段階で Pod の配置先を決める。
- Pod の障害診断は **スケジュール → イメージ取得 → OOM（137） → クラッシュ → Ready** の順に見ることで、症状ではなく根本原因にたどり着ける。
