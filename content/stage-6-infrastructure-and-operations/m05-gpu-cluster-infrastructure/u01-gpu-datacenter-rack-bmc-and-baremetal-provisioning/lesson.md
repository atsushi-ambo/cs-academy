# GPU Datacenter Foundations: Racks, Liquid Cooling, BMC/Redfish, and PXE Provisioning

GPUクラスタを安定運用する土台は、OSやコンテナよりもさらに下のレイヤー、すなわち**物理ラック・電源・冷却・BMC（帯域外管理）・ベアメタルプロビジョニング**にあります。本ユニットでは、一般公開されたDMTF Redfish・iPXE・NVIDIA公開リファレンス設計の原則に基づき、高密度GPUラックを安全かつ再現可能に立ち上げるための基礎を学びます。

## 1. ラック電力バジェットと A/B 冗長設計（Power Redundancy）

従来の汎用CPUラックが 5〜15 kW 程度だったのに対し、最新のGPUコンピュートラックは **30 kW 〜 120 kW 以上**の電力を消費します。電源系は上流のブレーカーやPDU（Power Distribution Unit）が1系統落ちてもラック全体が停止しないよう、独立した **Feed A / Feed B** の2系統（**1+1 / 2N 冗長**）で給電します。

```text
  [ Upstream Feed A: 40 kW ]       [ Upstream Feed B: 35 kW ]
              |                                |
         +----v----+                      +----v----+
         |  PDU A  |                      |  PDU B  |
         +----+----+                      +----+----+
              |                                |
              +----------+----------+----------+
                         |          |
                    [ Power Shelf (GPU Rack) ]
                      Steady load: 33.0 kW

  Normal: both feeds share load (~16.5 kW each)
  Feed A lost: Feed B MUST carry all 33.0 kW <= 35.0 kW (headroom: +2.0 kW)
```

ここで重要な鉄則は、冗長性を判定するときに `feed_a + feed_b` ではなく **より小さい残存フィード `min(feed_a_limit_kw, feed_b_limit_kw)`** を上限に使う点です。平時に2系統の合計以内でも、片系が落ちた瞬間に残りの1系統へ **100% の負荷**が移動します。ピーク時のスパイクに備え、`headroom_kw = round(min(a, b) - total_kw, 2) >= 0` を必ず確認します。

## 2. ダイレクト液冷（DLC）と CDU

空冷だけではラックあたり 30〜40 kW を超えると、必要な風量とファン電力が急増します。そこでGPUやCPUの上に**コールドプレート（Cold Plate）**を直接密着させ、冷却水を循環させる **Direct Liquid Cooling（DLC）** が採用されます。

```text
  Facility Chilled Water (Primary Loop)
                 |
            +----v----+
            |   CDU   |  Monitors: Supply/Return Temp, Delta-P, Flow, Leaks
            +----+----+
        Supply   |   ^   Return (warmed coolant)
                 v   |
      +------------------------+
      | Rack Manifold          |
      |  -> GPU Tray 1 (DLC)   |
      |  -> GPU Tray 2 (DLC)   |
      |  -> CPU / Switch       |
      +------------------------+
```

**CDU（Coolant Distribution Unit）** は1次側（建物冷水）と2次側（ラック内の純水・冷却液）の熱交換を担い、以下の4指標を継続監視します。

- **供給・還水温度（Supply / Return Temp）**：温度差（ΔT）で実効排熱量を把握。供給温度上限超過は熱暴走の前兆です。
- **差圧（Differential Pressure）**：ポンプ異常やマニホールド詰まりを検知。
- **流量（Flow Rate）**：全トレイに十分な冷却液が流れているか検証。
- **漏水センサー（Leak Detection）**：滴下や結露を早期検知し、自動弁遮断やアラート発報を行います。

なお、液冷ラックであっても NIC・NVMe・電源シェルフなど発熱の小さい部品には**空冷ファン**を併用するハイブリッド構造が一般的です。

## 3. Out-of-Band 管理：BMC と DMTF Redfish

OSがカーネルパニックを起こしたり、まだOSが1バイトも入っていない新品サーバーをどうやって制御するのでしょうか。答えはマザーボード上の独立した管理コントローラー **BMC（Baseboard Management Controller）** です。

BMCは本番データネットワークから物理的・論理的に分離された **Out-of-Band（帯域外）管理VLAN** に接続されます。これにより、ホストOSの状態に依存せず以下の操作ができます。

- 電源の ON / OFF / リセット / コールドブート
- 温度・ファン回転数・消費電力センサーの読み取り
- BIOS / BMC / NIC ファームウェアバージョンの取得
- 仮想ISOマウントと次回ブートデバイスの強制切り替え

従来のバイナリプロトコルである IPMI に代わり、現在は **DMTF Redfish**（HTTPS + JSON の REST API 標準）が主流です。

| エンドポイント例 | 主な取得・制御内容 |
| --- | --- |
| `/redfish/v1/Systems/1` | 電源状態、BIOS版、ワンタイムブート設定 |
| `/redfish/v1/Chassis/1/Power` | PSU状態、消費電力（`ConsumedWatts`） |
| `/redfish/v1/Chassis/1/Thermal` | 温度センサー、ファン回転数 |
| `/redfish/v1/UpdateService/FirmwareInventory` | 各コンポーネントのFWバージョン（BOM監査対象） |

> **セキュリティ原則**：BMCの管理インターフェースは絶対にインターネットへ公開しません。専用のプライベート管理VLAN・TLS証明書検証・強い認証情報・アクセス制御（ACL）で厳重に保護します。

## 4. Golden BOM と Configuration Drift 監査

数百台規模のGPUクラスタで「特定の1台だけ通信が遅い」「特定のジョブだけ落ちる」原因の多くは、**Configuration Drift（構成ドリフト）**——つまり承認済みの基準構成表 **Golden BOM（Bill of Materials）** からのズレです。

```text
Expected Golden BOM:
  { "bios": "2.4", "bmc": "1.9", "nic_fw": "28.39" }

Node inventory check:
  gpu-01: { "bios": "2.4", "bmc": "1.9", "nic_fw": "28.39" } -> compliant
  gpu-02: { "bios": "2.4", "bmc": "1.8" }                    -> drift
            missing:    ["nic_fw"]
            mismatched: {"bmc": {"actual": "1.8", "expected": "1.9"}}
```

自動化スクリプト（本ユニットの `audit_golden_bom`）では、**欠落（missing）** と **版数不一致（mismatched）** を明確に分離し、出力キーとリストをソートして再現性の高いレポートを生成します。

## 5. PXE / iPXE ベアメタルプロビジョニングと Idempotent 再開

台数が増えると手作業でのUSBインストールは破綻します。そこで、ネットワーク経由で起動イメージを配信する **PXE / iPXE** と、各段階の状態遷移を管理するパイプラインで構築します。

```text
  discovered -> pxe_booted -> os_installed -> configured -> accepted -> in_service
       |             |              |              |            |
   [failed=True] -> quarantined (isolate for repair / cable / RMA check)
```

1. **discovered**：BMCがネットワークブートを設定して電源投入。
2. **pxe_booted**：DHCPでIPとブートサーバー情報を受け取り、iPXE経由でカーネル・initrdを取得。
3. **os_installed**：自動インストーラがNVMeを初期化しLinuxを展開。
4. **configured**：SSH・ネットワーク・Golden BOMファームウェア・監視エージェントを適用。
5. **accepted**：バーンインテスト（温度・GPU・リンク健全性）を通過。
6. **in_service**：スケジューラに投入可能な本番状態。

現実のデータセンターでは配線不良や一時的なタイムアウトが必ず起きます。したがって、**Idempotent Provisioning（冪等なプロビジョニング）** が必須です。`plan_provisioning_resume` のように、失敗フラグが立ったノードは即座に `quarantined`（隔離）へ退避し、完了済みの健全ノード（`in_service`）は `ready`、途中まで完了したノードは**次の未完了ステージ**から安全に再開させます。未知のステージ名が紛れ込んだ場合は黙って無視せず、`ValueError` を送出して早期に検知します。

## よくあるミスと注意点

1. **冗長電力の過大評価**：`feed_a + feed_b` で判定すると、片系喪失時に即ブレーカーが落ちます。必ず `min(feed_a, feed_b)` で判定してください。
2. **浮動小数点誤差**：`10.1 + 10.2` は `20.299999999999997` になり得ます。`round(..., 2)` を通して kW 比較とレポート値を一貫させます。
3. **failed チェックの順序ミス**：`in_service` チェックの後ろに `if failed:` を書くと、稼働中に障害を起こしたノードが誤って `ready` のまま残ります。
4. **未知ステージの握り潰し**：typo やスキーマ変更で未知ステージが来たときにデフォルト値で流すと誤った再インストールを引き起こします。必ず例外で止めます。

## ポイント要約（日本語）

- **1+1 冗長性**は `min(feed_a, feed_b) >= total_kw` で判定し、片系喪失時の **headroom（余力）** を確保する。
- **DLC（液冷）** では **CDU** が温度・差圧・流量・漏水センサーを監視し、高発熱GPUを効率よく冷却する。
- **BMC / DMTF Redfish** により、OS非依存の **Out-of-Band 管理** を HTTPS + JSON で自動化できる。必ず管理VLANで隔離する。
- **Golden BOM 監査**では `missing`（欠落）と `mismatched`（版数違い）を切り分け、ドリフトを定量化する。
- **PXE / iPXE プロビジョニング**は段階別パイプラインで管理し、`failed=True` は即 `quarantined`、途中ノードは次ステージから冪等に再開させる。
