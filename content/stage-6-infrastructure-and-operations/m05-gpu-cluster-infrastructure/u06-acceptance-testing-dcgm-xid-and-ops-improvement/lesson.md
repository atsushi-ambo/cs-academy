# GPU Cluster Operations: Acceptance Testing, DCGM/Xid Triage, RMA, and Ops Improvement

構築が終わった GPU クラスターを本番運用へ渡すとき、最も重要なのは **「悪いノードを本番に入れない仕組み」** と **「故障したノードを素早く切り離し、原因と数値を残して改善する仕組み」** です。

このユニットでは、[NVIDIA DCGM Diagnostics](https://docs.nvidia.com/datacenter/dcgm/latest/user-guide/dcgm-diagnostics.html)、[NVIDIA Xid Errors](https://docs.nvidia.com/deploy/xid-errors/)、[NVIDIA GPU Debug Guidelines](https://docs.nvidia.com/deploy/gpu-debug-guidelines/) の公開情報に基づき、検収テスト（Acceptance Testing）・Xid トリアージ・RMA 隔離フロー・運用 KPI の 4 本柱を実装しながら学びます。

---

## 1. Acceptance Testing（受け入れ試験）パイプライン

GPU サーバーは OS が起動して `nvidia-smi` に 8 枚表示されていても、本番学習に耐えるとは限りません。メモリ不良、サーマルペースト塗布不良、NVLink リンク劣化、NIC のファームウェア不一致などが潜んだまま本番プールへ入れると、大規模分散学習の途中で何度もジョブが落ち、クラスター全体の計算時間を浪費します。

標準的な受け入れゲートは次の 5 段階をすべて通過したノードだけを有効化します。

```text
  [1. BOM Check]  -->  [2. DCGM Diag]  -->  [3. ECC / Xid]  -->  [4. NCCL busbw]  -->  [5. Smoke Job]
         |                   |                    |                    |                     |
         +-------------------+--------------------+--------------------+---------------------+
                                                  |
                                    Collect ALL failure reasons
                                    in deterministic fixed order
```

### `evaluate_acceptance_gate` が全理由を返す理由

もし最初の `bom_mismatch` で `return` してしまうと、部品交換が終わったあとで `dcgm_failed` が見つかり、さらに再試験後に `nccl_below_threshold` が見つかる…という **往復の無駄（長いリードタイム）** が発生します。

独立した `if` 文で 8 項目を固定順に評価すれば、1 回の検収実行で修正すべき項目がすべて揃います。

| 順序 | 理由コード | 判定条件 |
| ---: | --- | --- |
| 1 | `bom_mismatch` | `not report["bom_ok"]` |
| 2 | `dcgm_failed` | `not report["dcgm_ok"]` |
| 3 | `over_temperature` | `report["max_temp_c"] > thresholds["max_temp_c"]` |
| 4 | `ecc_uncorrectable` | `report["uncorrectable_ecc"] > 0` |
| 5 | `critical_xid` | `report["critical_xids"] > 0` |
| 6 | `nccl_missing` | `report["nccl_busbw_gbps"] is None` |
| 7 | `nccl_below_threshold` | `report["nccl_busbw_gbps"] < thresholds["min_busbw_gbps"]` |
| 8 | `smoke_job_failed` | `not report["smoke_job_ok"]` |

境界値に注意します。温度がちょうど上限（`max_temp_c == threshold`）、帯域がちょうど下限（`nccl_busbw_gbps == min_busbw_gbps`）であれば **合格** です。また `None` を `<` で比較すると `TypeError` になるため、必ず `is None` を先に判定します。

---

## 2. DCGM と NVIDIA Xid エラーの一次トリアージ

**DCGM（Data Center GPU Manager）** は GPU の温度・電力・ECC カウンタ・NVLink 状態などを継続監視し、`dcgmi diag` によるレベル別の診断（Level 1〜4）を実行します。一方、実行中の重大イベントはドライバから **Xid error** としてカーネルログ（`dmesg` / `journalctl`）へ記録されます。

すべての Xid を「即ハード交換」と判断すると不要な RMA が増え、逆に「とりあえず再起動」で流すと故障ノードがジョブを壊し続けます。公開ドキュメントに基づく代表的な分類は次の通りです。

| 分類 | 代表 Xid コード | 内容の例 | アクション文字列 |
| --- | --- | --- | --- |
| Hardware / RMA | `48, 74, 79, 95` | 48: Double Bit ECC、74: NVLink Error、79: Fallen off the bus、95: Uncontained ECC | `rma_quarantine` |
| Resettable / Contained | `63, 64, 94` | 63/64: ECC page retirement / row remapping、94: Contained ECC | `drain_reset_retest` |
| App / Driver | `13, 31, 43` | 13: Graphics Engine Exception、31: Memory Page Fault、43: GPU stopped processing | `app_or_driver_check` |
| なし（正常） | `[]` | エラーなし | `healthy` |
| 未分類 | 上記以外の非空 | 未知・要個別調査のコード | `manual_investigation` |

### 混在時の優先順位

1 つのノードが短時間に `[13, 64, 79]` のように複数の Xid を吐いた場合、最も厳しいアクションを優先します。

```text
  rma_quarantine  >  drain_reset_retest  >  app_or_driver_check  >  manual_investigation
```

> **鉄則**：未知の Xid コード（例：`[999]`）を `healthy` に倒してはいけません。自動判定できないものは必ず `manual_investigation` として人手の調査キューへ流します。

---

## 3. Quarantine（隔離）から RMA までのライフサイクル

重大なハードウェア障害（`rma_quarantine`）を検知したら、**「ジョブを壊し続ける前に切り離し、証拠を残して確実に交換する」** 流れを標準化します。

```text
  [Xid / DCGM Alert]
          |
          v
  1. Cordon / Drain       (新規ジョブ投入を停止し、稼働中ジョブを退避)
          |
          v
  2. Quarantine Label     (スケジューラから隔離し理由・日時を付与)
          |
          v
  3. Evidence Bundle      (dmesg, nvidia-smi -q, dcgmi diag, nvidia-bug-report.sh)
          |
          v
  4. Reset & Retest?      (一過性なら DCGM 再試験 -> 合格で復帰)
          | 再現 or 致命的
          v
  5. RMA Ticket & Swap    (ベンダーへ証拠提出 -> 交換 -> 再び Acceptance Gate!)
```

交換後のノードは **絶対にそのまま本番へ戻さず**、必ずセクション 1 の受け入れゲート（Acceptance Gate）を最初から通し直します。新品や交換品でも初期不良（DOA）やファームウェア不一致が珍しくないためです。

---

## 4. Fleet Ops Metrics（運用 KPI）と継続的改善

「障害対応を頑張っている」感覚だけでは、経営層とも開発チームとも改善の優先順位を合意できません。少なくとも次の 4 つの指標を週次・月次で追いかけます。

```text
  available_gpu_h   =  1,000 h  (提供可能な健全GPU時間)
    └─ allocated    =    800 h  --> allocation_rate_pct = 80.0%
         └─ active  =    620 h  --> utilization_pct     = 77.5%  (分母は allocated!)
         └─ goodput =    540 h  --> goodput_pct         = 67.5%  (分母は allocated!)
```

- **Allocation Rate（割当率）**：`100 * allocated_gpu_h / available_gpu_h`。スケジューラの需給バランスや待機キューの詰まりを示す。
- **Utilization（稼働率）**：`100 * active_compute_h / allocated_gpu_h`。割当済み GPU がどれだけ実際に演算しているか。低い場合はデータローダ待ちや過剰な GPU 要求を疑う。
- **Goodput（グッドプット）**：`100 * goodput_h / allocated_gpu_h`。**クラッシュ・ハング・リトライで捨てられた時間を差し引いた正味の成果比率**。`allocation_rate_pct` が 95% でも `goodput_pct` が 55% なら、不良ノードや不安定なチェックポイント戦略が計算資源を燃やしているサイン。
- **Mean MTTR（平均復旧時間）**：障害検知からノード復帰（または代替投入）までの平均時間（分）。

### 運用改善の具体的な回し方（Feedback Loop）

1. **上位の失敗理由をパレート分析する**：受け入れ試験と隔離チケットの理由コード（`nccl_below_threshold`、`critical_xid` など）を毎週集計し、上位 1〜2 個の原因に自動化の投資を集中する。
2. **「人手の判断」をランブックからコードへ移す**：何度も同じ Xid トリアージを人間がやっていたら、閾値・分類ロジックをテスト付きの Python ツールへ落とし込み、MTTR と対応ブレを減らす。
3. **Goodput の劣化をアラート化する**：割当率だけでなく Goodput 低下を追うことで、「表面上は満席なのに学習が進まない」状態を早期に検知できる。

---

## 5. よくある失敗パターン（Common Mistakes）

| 失敗パターン | 起きること | 対策 |
| --- | --- | --- |
| 受け入れ試験で `elif` を使う | 最初の1件しか返らず修正往復が増える | 独立した `if` で全理由を収集する |
| `nccl_busbw_gbps < min_bw` を先に書く | `None` のときに `TypeError` で落ちる | `is None` チェックを先頭に置く |
| Xid `63/64/94` を `48/74/79/95` より先に判定 | 致命的な GPU 落ち（79）を見逃す | RMA グループを最優先で判定する |
| `allocated_gpu_h == 0` のまま割り算 | メンテナンス週に `ZeroDivisionError` | 0 のときは `0.0` を返すガードを入れる |
| 割当率だけを成功指標にする | 障害リトライで埋まった「見せかけの満席」を見逃す | Goodput と MTTR をセットで追跡する |

---

## ポイント要約（まとめ）

- **Acceptance Gate**：BOM → DCGM → ECC/Xid → NCCL → Smoke Job を固定順で全項目評価し、合格したノードだけを本番プールに入れる。
- **Xid Triage**：`{48,74,79,95}`（RMA隔離） > `{63,64,94}`（ドレイン・リセット・再試験） > `{13,31,43}`（アプリ・ドライバ確認） > 未知（要調査）。空なら `healthy`。
- **RMA Lifecycle**：隔離 → 証拠保全 → 再試験または RMA → 交換後は再び Acceptance Gate。
- **Fleet Ops KPI**：`allocation_rate_pct`・`utilization_pct`・`goodput_pct`・`mean_mttr_min` を揃えて計測し、データに基づいて運用を改善し続ける。
