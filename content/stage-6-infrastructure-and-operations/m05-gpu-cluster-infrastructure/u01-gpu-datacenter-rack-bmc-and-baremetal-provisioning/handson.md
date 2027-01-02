# Terminal Lab: Audit Simulated Redfish JSON, Power Redundancy, and Provisioning

このハンズオンでは、Mac / Linux のローカル環境で**シミュレートされた Redfish JSON と電力データ**をPythonで監査します。実機のGPUラックやBMCは不要です。

## 何がローカルで動かせ、何が実機必須か

| 項目 | Mac / Linux ローカル環境 | 実機 GPU ラック / 管理VLAN |
| --- | --- | --- |
| ラック電力冗長性計算 (`min(feed_a, feed_b)`) | 実行可能（Python 3） | 実測値は PDU/Redfish から取得 |
| Redfish JSON スキーマ解析・Golden BOM 監査 | 実行可能（模擬JSON） | 実機 BMC の `/redfish/v1/...` へ HTTPS 接続 |
| プロビジョニング状態遷移・再開計画 | 実行可能（Python 3） | DHCP/TFTP/iPXE サーバーと物理NICのPXEブート |
| 冷却液の流量・漏水センサー・物理電源制御 | 模擬データのみ | 実機 CDU / BMC ハードウェアが必須 |

## Step 1: 模擬 Redfish Chassis / Firmware JSON を監査する

```sh
python3 - <<'EOF'
import json

redfish_chassis = {
    "Id": "Rack-01",
    "Power": {"ConsumedWatts": 33000},
    "FeedLimitsKw": {"A": 40.0, "B": 35.0},
}

total_kw = round(redfish_chassis["Power"]["ConsumedWatts"] / 1000, 2)
surviving_kw = min(redfish_chassis["FeedLimitsKw"]["A"], redfish_chassis["FeedLimitsKw"]["B"])
headroom_kw = round(surviving_kw - total_kw, 2)
print(json.dumps({
    "rack": redfish_chassis["Id"],
    "total_kw": total_kw,
    "survives_single_feed_loss": total_kw <= surviving_kw,
    "headroom_kw": headroom_kw,
}, indent=2))
EOF
```

期待出力：

```text
{
  "rack": "Rack-01",
  "total_kw": 33.0,
  "survives_single_feed_loss": true,
  "headroom_kw": 2.0
}
```

## Step 2: Golden BOM ドリフトと再開計画を実行する

```sh
python3 - <<'EOF'
expected_bom = {"bios": "2.4", "bmc": "1.9", "nic_fw": "28.39"}
inventory = {
    "node-01": {"bios": "2.4", "bmc": "1.9", "nic_fw": "28.39"},
    "node-02": {"bios": "2.4", "bmc": "1.8"},
}

compliant, drift = [], {}
for node, actual in inventory.items():
    missing = sorted(c for c in expected_bom if c not in actual)
    mismatched = {
        c: {"actual": actual[c], "expected": v}
        for c, v in expected_bom.items()
        if c in actual and actual[c] != v
    }
    if not missing and not mismatched:
        compliant.append(node)
    else:
        drift[node] = {"missing": missing, "mismatched": mismatched}

print("compliant:", sorted(compliant))
print("drift:", drift)
EOF
```

## Step 3: OS / 環境情報の確認（Mac と Linux VM の違い）

```sh
uname -s -r -m
python3 --version
```

Mac では `Darwin` が表示されます。`systemd` や物理PCIe / IPMIデバイスは Mac ホストには存在しないため、Linux固有の起動設定を検証する場合は別途 Linux VM またはコンテナを利用します。

## Step 4: 壊して観察する

1. Step 1 で `ConsumedWatts` を `36000` に変更して再実行してください。`Feed A` (40 kW) 以内であっても `Feed B` (35 kW) を超えるため、`survives_single_feed_loss` が `false`、`headroom_kw` が `-1.0` になることを確認します。
2. Step 2 の `inventory["node-01"]` から `"nic_fw"` を削除し、`node-01` が `compliant` から `drift` に移動することを確認してください。
3. Step 1 の `min(...)` をうっかり `max(...)` に変えた場合、`ConsumedWatts: 36000` で偽陽性（安全と誤判定）になる危険を観察してください。

## チェックリスト

- [ ] ローカルで `total_kw: 33.0` と `headroom_kw: 2.0` を確認した。
- [ ] `node-01` が compliant、`node-02` が drift と判定された。
- [ ] Mac ローカル検証と実機 BMC / CDU 検証の境界を説明できる。
- [ ] 「壊して観察する」で 36 kW 超過時の `headroom_kw: -1.0` を確認した。
