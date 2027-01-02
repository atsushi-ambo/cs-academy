# GPU on Kubernetes: Device Plugin, NVIDIA GPU Operator, MIG, and DRA

Kubernetes は標準状態では CPU とメモリしか理解しません。GPU をクラスタ上の計算資源として安全・効率的にスケジューリングするには、**Device Plugin**、**NVIDIA GPU Operator**、**MIG / Time-Slicing** による共有設計、そして次世代の **Dynamic Resource Allocation (DRA)** を組み合わせて理解する必要があります。

## 1. Device Plugin と Extended Resource の仕組み

各 GPU ノード上では、**Device Plugin** が DaemonSet として動作し、`kubelet` の Unix ドメインソケット（`/var/lib/kubelet/device-plugins/`）へ自身の GPU デバイスを登録します。するとノードの `status.allocatable` に `nvidia.com/gpu: 8` のような **extended resource（拡張リソース）** が公開されます。

```text
+---------------------------------------------------------------+
| GPU Node                                                      |
|                                                               |
|  [NVIDIA Device Plugin] --Unix socket--> [kubelet]            |
|        (discovers GPUs)                   |                   |
|                                           | status.allocatable|
|                                           | nvidia.com/gpu: 8 |
|                                           v                   |
|                                    [kube-apiserver]           |
|                                           ^                   |
|                                           | filter & bind     |
|                                    [kube-scheduler]           |
+---------------------------------------------------------------+
```

extended resource には次の重要な制約があります。

- **整数単位のみ**：`0.5` のような小数リクエストはできません。
- **オーバーコミット不可**：`requests` と `limits` は同じ整数値になります。
- **物理属性の区別が粗い**：標準では「同一種類の `nvidia.com/gpu` が何枚あるか」というカウンタにすぎず、VRAM 容量や接続トポロジの条件はノードラベルに頼る必要があります。

## 2. GPU Pod が `Pending` になる原因の診断カスケード

GPU Pod が `Pending` のまま動かないときは、ランダムにログを見るのではなく **kube-scheduler の絞り込み順** に従って原因を切り分けます。

```text
All Nodes
   |
   |  1. ready == True ?
   +--> (0 nodes) --> "NoReadyNodes"
   |
   |  2. labels match all node_selector ?
   +--> (0 nodes) --> "LabelMismatch"
   |
   |  3. all NoSchedule taints tolerated ?
   +--> (0 nodes) --> "TaintMismatch"
   |
   |  4. allocatable_gpus - allocated_gpus >= gpu_request ?
   +--> (0 nodes) --> "InsufficientGPU"
   |
   v
"Scheduled"
```

### Taint / Toleration 判定の注意点

- 対象はスケジューリングをブロックする `effect == "NoSchedule"` の Taint です（`PreferNoSchedule` は必須条件ではありません）。
- Toleration の `effect` が空文字 `""` の場合は、すべての `effect` にマッチします。
- `operator == "Exists"` の場合、`value` は無視されます。さらに `key` が空文字 `""` ならすべての Taint キーにマッチします。
- `operator == "Equal"` の場合は、`key` と `value` の両方が完全一致する必要があります。

また、GPU 空き枚数は必ず `allocatable_gpus - allocated_gpus` で計算します。総枚数だけを見てしまうと、すでに他 Pod に割り当て済みのノードを「空きあり」と誤判定してしまいます。

## 3. NVIDIA GPU Operator の構成要素

数百台の GPU ノードへドライバ・Container Toolkit・Device Plugin・監視ツールを手作業で配布するとバージョン不整合（drift）が起きます。**NVIDIA GPU Operator** はこれら一式を Kubernetes マニフェスト（DaemonSet / ConfigMap / CRD）として宣言的に管理します。

| コンポーネント | 役割 |
| --- | --- |
| **NVIDIA Driver** | ホスト OS にカーネルドライバが未導入の場合にコンテナ化して提供 |
| **Container Toolkit** | コンテナ実行環境へ GPU デバイスファイルとライブラリをマウント |
| **Device Plugin** | `nvidia.com/gpu` を `kubelet` に登録。Time-Slicing 設定も担当 |
| **GPU Feature Discovery (GFD)** | GPU モデル名・VRAM・MIG 対応状況などをノードラベルへ自動付与 |
| **MIG Manager** | ラベルや ConfigMap に基づき MIG プロファイルを宣言的に再構成 |
| **DCGM Exporter** | 稼働率・温度・メモリ使用量・ECC/XID エラーを Prometheus 形式で公開 |

> 注意：ノード OS イメージ側にすでにドライバを組み込む運用（pre-installed driver）では、GPU Operator の Driver コンポーネントを無効化します。二重管理はカーネルバージョン不一致の原因になります。

## 4. GPU 共有戦略の選択：Exclusive / MIG / Time-Slicing

高価な GPU の稼働率を上げるには、ワークロードの要件に応じて 3 つの方式を使い分けます。

```text
Workload Input
  |
  +-- multi_node_training == True OR vram_fraction > 0.5 --> "exclusive"
  |
  +-- multi_tenant_isolation == True                     --> "mig"
  |
  +-- otherwise                                          --> "time-slicing"
```

| 方式 | 隔離レベル | 向いている用途 | 主な制約 |
| --- | --- | --- | --- |
| **Exclusive（専有）** | 完全専有 | マルチノード学習、大規模推論（VRAM > 50%） | 小規模ジョブではアイドル資源が増える |
| **MIG（Multi-Instance GPU）** | ハードウェア隔離（SM・L2・VRAM・障害） | マルチテナント推論、Jupyter 環境 | 対応 GPU のみ、プロファイル変更に制約 |
| **Time-Slicing（時分割）** | 隔離なし（ソフトウェア切替） | 開発・検証、信頼できる軽量推論 | VRAM 枯渇や 1 Pod の障害が他 Pod に波及 |

### MIG スライスのパッキング

MIG では 1 枚の対応 GPU を合計 7 スライスなどの枠で分割し、有効なスライスサイズ **`1, 2, 3, 4, 7`** を組み合わせて **GPU Instance** を作成します。たとえば合計 7 スライスの場合、`4 + 3` や `2 + 2 + 3` や `1 * 7` のように詰め込めます。

順次パッキング（greedy sequential packing）では、残りスライス数が要求サイズ以上（`remaining >= needed`）なら割り当てて残数を減らし、足りなければ `rejected` に記録して **ループを止めずに次の要求** を確認します。小さい要求が後ろにあれば、隙間（fragmentation）を埋められるためです。

```text
total_slices = 7
requests = [("a", 4), ("b", 4), ("c", 3)]

  step "a" (4): 7 >= 4 -> allocated=["a"], remaining=3
  step "b" (4): 3 >= 4 -> False -> rejected=["b"], remaining=3
  step "c" (3): 3 >= 3 -> allocated=["a", "c"], remaining=0
```

## 5. Dynamic Resource Allocation (DRA) とは

Device Plugin の extended resource モデルはシンプルですが、次のような要求を自然に表現できません。

- 「VRAM が 40 GB 以上で、特定のインターコネクト属性を持つ GPU」
- 「同じ Pod 内の複数コンテナや複数 Pod 間で、明示的な設定付きでデバイスを共有」
- 「起動時にドライバ固有の構造化パラメータ（例：キャッシュ設定やパーティション指定）を適用」

**Dynamic Resource Allocation (DRA)** は、PersistentVolume/PersistentVolumeClaim の設計思想を GPU などのデバイスへ拡張した API です。

- **`DeviceClass`**：利用可能なデバイスの種類と属性フィルタ条件を定義
- **`ResourceClaim` / `ResourceClaimTemplate`**：Pod が求めるデバイス要件と実際の割り当て状態を保持
- **Structured Parameters**：スケジューラ自身が属性・容量・制約を読み取って直接マッチングできるため、ノード上のプラグイン任せだった割り当てより高速かつ柔軟

## 6. よくある落とし穴

1. **`LabelMismatch` と `TaintMismatch` の混同**：GPU ノードに `nvidia.com/gpu=present:NoSchedule` の Taint が付いているのに Toleration を忘れると、ラベルが合っていても配置されません。
2. **`operator: "Exists"` なのに `value` を比較する**：`Exists` では `value` は無視されます。ここを厳密比較すると本来通るはずの Pod を誤って弾きます。
3. **MIG の `>` と `>=` ミス**：残りスライスがちょうど `3` のときにサイズ `3` の要求を弾くオフバイワンに注意。
4. **Time-Slicing をマルチテナント本番で使う**：メモリ隔離がないため、隣り合う Pod の OOM や障害が互いに影響します。

## ポイント要約（日本語）

- **Device Plugin / Extended Resource**：`nvidia.com/gpu` を整数単位で `kubelet` に登録し、オーバーコミット不可で割り当てる仕組み。
- **Pending 診断カスケード**：`NoReadyNodes` → `LabelMismatch` → `TaintMismatch` → `InsufficientGPU` → `Scheduled` の順で絞り込む。
- **GPU Operator**：Driver・Container Toolkit・Device Plugin・GFD・MIG Manager・DCGM Exporter を宣言的に統合管理する。
- **共有戦略**：学習や VRAM > 50% は **exclusive**、マルチテナント隔離が必要なら **mig**、それ以外の軽量共有は **time-slicing**。
- **DRA**：整数カウンタの限界を超え、`DeviceClass` / `ResourceClaim` で構造化パラメータベースのデバイス割り当てを行う。
