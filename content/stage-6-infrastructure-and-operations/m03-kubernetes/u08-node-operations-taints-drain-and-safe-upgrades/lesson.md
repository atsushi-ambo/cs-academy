# Kubernetes Node Operations: Taints, Tolerations, Drain, and Safe Rolling Upgrades

アプリケーションを無事に Kubernetes 上で動かせるようになった後、次に直面する本番運用の山場が **ノードメンテナンスとローリングアップグレード** です。OS のセキュリティパッチ適用、カーネル更新、Kubernetes マイナーバージョンアップは必ず発生します。
このユニットでは、サービスを止めずにノードを扱うための **taint / toleration**、**cordon / drain / uncordon**、**PodDisruptionBudget (PDB)**、そして **acceptance gate 付きローリング更新** を学びます。

## Taint と Toleration: ノードの「立ち入り制限」

実運用では、すべての Worker Node が同じ役割を持つわけではありません。GPU 搭載ノード、システム基盤専用ノード、メンテナンス予定ノードなど、特定の Pod だけを受け入れたい場面が頻繁にあります。

- **taint（ノード側）**: ノードに貼る「許可証がない Pod はお断り」のラベル（`key`, `value`, `effect`）。
- **toleration（Pod 側）**: 特定の taint を許容して配置できるようにする許可証（`key`, `operator`, `value`, `effect`）。

```text
Worker Node: [ taint: dedicated=gpu:NoSchedule ]
    |
    +-- Pod A (toleration なし)             --> X 配置拒否 (Pending)
    +-- Pod B (dedicated=gpu:NoSchedule)    --> O 配置許可
    +-- Pod C (key="", Exists, effect="")   --> O 全 taint を許容
```

### 3つの Effect の違い

| Effect | 新規 Pod（未許容） | 既存 Pod（未許容） | 本ユニットのハード判定 |
| --- | --- | --- | --- |
| `NoSchedule` | 配置しない | そのまま動き続ける | 必須（マッチ必要） |
| `NoExecute` | 配置しない | 退避（evict）させる | 必須（マッチ必要） |
| `PreferNoSchedule` | 可能な限り避ける | そのまま動き続ける | 非必須（ソフト制約） |

### Toleration マッチングの正確なルール

公式ドキュメントに基づき、1つの toleration が1つの taint にマッチする条件は次の2つを**両方**満たすことです。

1. **Effect の一致**: `tol["effect"] == ""`（空文字＝全効果に一致）または `tol["effect"] == taint["effect"]`。
2. **Key / Value の一致**:
   - `operator == "Exists"` の場合、`value` は無視され、`tol["key"] == ""`（全キーに一致）または `tol["key"] == taint["key"]` なら一致。
   - `operator == "Equal"` の場合、`tol["key"] == taint["key"]` **かつ** `tol["value"] == taint["value"]` なら一致。

そしてノードに複数の `NoSchedule` / `NoExecute` taint が付いている場合は、**すべてのブロッキング taint を少なくとも1つの toleration がカバーしていること**が必要です。1つでも未許容の taint が残ればスケジュールできません。

> **よくある勘違い**: toleration は「そのノードに**強制配置**する設定」ではありません。あくまで「taint による拒否を無効化する」だけです。特定のノードに寄せたい場合は `nodeSelector` や `nodeAffinity` と組み合わせて使います。

## Cordon・Drain・Uncordon: 計画メンテナンスの3手順

稼働中の Worker Node をいきなり再起動すると、載っている Pod が突然消えてリクエストエラー（5xx）が発生します。安全なメンテナンスは次の3手順で行います。

```text
[1. cordon]                  [2. drain]                  [3. upgrade & gate]      [4. uncordon]
新規 Pod の流入を停止  --->  既存 Pod を安全に退避  --->  OS / k8s 更新 & 検証 --->  スケジュール再開
(NoSchedule taint 付与)      (graceful termination)       (合格したら次へ)          (taint 解除)
```

- **`cordon`**: ノードを `SchedulingDisabled`（`node.kubernetes.io/unschedulable:NoSchedule`）にします。既存の Pod は止まりません。
- **`drain`**: 既存 Pod に終了シグナル（`SIGTERM`）を送り、処理中リクエストを終える **graceful termination** を待って別ノードへ移します。DaemonSet は通常 `--ignore-daemonsets` で無視します。
- **`uncordon`**: アップグレードと検証がすべて合格した後、再び新規 Pod を受け入れる状態へ戻します。

## PodDisruptionBudget (PDB) による可用性ガード

複数のノードを同時に drain したり、単一ノードの drain で同じアプリの Pod が一度に退避されたりすると、レプリカが一瞬ゼロになって障害になります。これを防ぐのが **PodDisruptionBudget (PDB)** です。

`minAvailable` を指定した場合、退避の可否は次のシンプルな不等式で決まります。

```text
ready_pods - evicting_count >= min_available
```

たとえば `ready_pods = 3`、`min_available = 2` の場合:
- `evicting_count = 1`: `3 - 1 = 2 >= 2` → **許可（True）**
- `evicting_count = 2`: `3 - 2 = 1 < 2` → **拒否（False）**（drain は待機してサービスを守る）

入力値（`ready_pods`, `min_available`, `evicting_count`）のいずれかが負の数の場合は不正データとして `ValueError` を送出します。

## Acceptance Gate 付きローリングノードアップグレード

クラスタ全体を更新するときは、**1台ずつ順番に（one-by-one）** 更新し、毎回 **acceptance gate（受け入れ検証）** を通します。

```text
for node in [node-1, node-2, node-3, ...]:
    cordon(node)
    drain(node)              # PDB を尊重して退避
    upgrade(node)            # OS / containerd / kubelet 更新
    if acceptance_gate(node) is True:
        uncordon(node)
        upgraded.append(node)
    else:
        # failed node は cordoned のまま残し、即時停止！
        failed_node = node
        untouched = remaining_nodes
        break
```

実務で gate に含める代表的な確認項目は次のとおりです。
- 対象ノードが `Ready` に戻り、期待バージョンの kubelet で参加していること
- CNI・DNS・監視エージェントなどの必須 DaemonSet がすべて正常なこと
- 検証用 Pod がスケジュールされ、Readiness probe を通過すること
- 5xx エラー率やレイテンシが悪化していないこと

1台でも gate が失敗したら、**次のノードへ絶対に手を出さずに停止**します。これにより障害の影響範囲（blast radius）を最大1ノードに封じ込められます。

## よくある運用事故とアンチパターン

1. **`taint` の一部だけ toleration を付けてしまう**: `gpu` だけ許容して `zone` を忘れると、Pod は `Pending` のまま進みません。
2. **ゲート失敗後もループを続けてしまう**: 最初の異常ノードで `break` しないと、壊れた設定やパッケージがクラスタ全ノードへ波及し、全断に発展します。
3. **PDB を無視して強制退避する**: `--disable-eviction` を安易に使うと、稼働中のレプリカが `minAvailable` を割り込み利用者に影響が出ます。
4. **失敗ノードを慌てて `uncordon` する**: 原因が未解消のノードを戻すと、再び新規 Pod が配置されて障害が拡大します。調査完了まで cordoned のまま維持してください。

## まとめ

- **taint / toleration** は `NoSchedule`・`NoExecute` のハード制約をすべての taint について検証し、`Exists` や空文字ワイルドカードを正確に扱う。
- **cordon → drain → upgrade → gate → uncordon** の順序を守り、`drain` 中は **PDB**（`ready_pods - evicting_count >= min_available`）で可用性を守る。
- ローリングノードアップグレードは **最初の gate 失敗で即時停止**し、失敗ノードを cordoned のまま、後続ノードを `untouched` に保つ。
