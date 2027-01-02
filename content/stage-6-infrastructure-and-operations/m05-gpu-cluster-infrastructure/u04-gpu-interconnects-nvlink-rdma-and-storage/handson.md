# Hands-on Lab: NCCL Bus Bandwidth, Bottleneck Triage & Checkpoint I/O

このラボでは、手元の macOS（または Linux）上で Python を使って動かせる検証と、実機 GPU / InfiniBand / RoCEv2 / 並列 FS 環境でしか実行できない検証を分けて確認します。

## 何がローカルで動き、何が実機必要か

| 検証項目 | ローカル (Mac / CPU のみ) | 実機クラスタが必要 |
| --- | --- | --- |
| `nccl_bus_bandwidth` 計算・ランク数スケーリング比較 | 実行可能 (`python3`) | 不要 |
| `classify_network_bottleneck` 切り分けシミュレーション | 実行可能 (`python3`) | 不要 |
| `estimate_checkpoint_io_time` の Writer / 上限検証 | 実行可能 (`python3`) | 不要 |
| `nccl-tests` (`all_reduce_perf`) の実測定 | 不可 | 必要（複数 GPU） |
| `ibstat`, `ethtool -S`, PFC / ECN / FEC カウンタ取得 | 不可 | 必要（IB / RoCEv2 NIC） |
| Lustre 計測・GPUDirect Storage (`gdsio`) 実測 | 不可 | 必要（NVMe/GDS 対応環境） |

## Step 1: NCCL 帯域とボトルネック切り分けを Python で実行

```sh
python3 - <<'EOF'
def nccl_bus_bandwidth(bytes_count, elapsed_sec, num_ranks):
    algbw = (bytes_count / 1e9) / elapsed_sec
    busbw = 0.0 if num_ranks == 1 else algbw * (2 * (num_ranks - 1) / num_ranks)
    return {"algbw_gbps": round(algbw, 3), "busbw_gbps": round(busbw, 3)}

def classify_network_bottleneck(metrics):
    if not metrics["link_up"]:
        return "LinkDown"
    if metrics["fec_uncorrectable"] > 0 or metrics["ber_high"]:
        return "OpticsOrCableDegradation"
    if metrics["pfc_pause_pct"] >= 5.0:
        return "CongestionOrPFCStorm"
    if metrics["busbw_ratio"] < 0.8:
        return "TopologyOrRoutingBottleneck"
    return "Healthy"

for ranks in [1, 2, 4, 8, 64]:
    print(f"ranks={ranks:>2} -> {nccl_bus_bandwidth(8_000_000_000, 0.08, ranks)}")

samples = [
    ("healthy", {"link_up": True, "fec_uncorrectable": 0, "ber_high": False, "pfc_pause_pct": 0.2, "busbw_ratio": 0.92}),
    ("pfc_edge", {"link_up": True, "fec_uncorrectable": 0, "ber_high": False, "pfc_pause_pct": 5.0, "busbw_ratio": 0.90}),
    ("optics_vs_pfc", {"link_up": True, "fec_uncorrectable": 1, "ber_high": False, "pfc_pause_pct": 10.0, "busbw_ratio": 0.50}),
]
for name, m in samples:
    print(f"{name:>14} -> {classify_network_bottleneck(m)}")
EOF
```

期待される出力:

```text
ranks= 1 -> {'algbw_gbps': 100.0, 'busbw_gbps': 0.0}
ranks= 2 -> {'algbw_gbps': 100.0, 'busbw_gbps': 100.0}
ranks= 4 -> {'algbw_gbps': 100.0, 'busbw_gbps': 150.0}
ranks= 8 -> {'algbw_gbps': 100.0, 'busbw_gbps': 175.0}
ranks=64 -> {'algbw_gbps': 100.0, 'busbw_gbps': 196.875}
       healthy -> Healthy
      pfc_edge -> CongestionOrPFCStorm
 optics_vs_pfc -> OpticsOrCableDegradation
```

## Step 2: チェックポイント書込時間の頭打ちを観察

```sh
python3 - <<'EOF'
def estimate_checkpoint_io_time(param_billions, bytes_per_param, storage_cap_gbps, writers, per_writer_gbps):
    total_gb = param_billions * bytes_per_param
    effective_gbps = min(storage_cap_gbps, writers * per_writer_gbps)
    return round(total_gb / effective_gbps, 2)

for w in [2, 4, 8, 12, 16, 32]:
    t = estimate_checkpoint_io_time(70, 16, 280, w, 25)
    print(f"writers={w:>2}  agg={w * 25:>3} GB/s  eff={min(280, w * 25):>3} GB/s  time={t:>5.2f} s")
EOF
```

`writers=12`（300 GB/s）以降はストレージ上限 `280 GB/s` で頭打ちになり、`time` が `4.00 s` から減らないことを確認できます。

## 壊して観察する

1. Step 1 の `nccl_bus_bandwidth` から係数 `2 *` を外して再実行してみましょう。`ranks=8` の `busbw` が `175.0` から `87.5` に半減し、正常なリンク性能を半分に見誤ることを確認できます。
2. `classify_network_bottleneck` の `pfc_pause_pct >= 5.0` を `> 5.0` に変え、さらに `busbw_ratio < 0.8` のチェックを上に移動してみましょう。`pfc_edge` が `Healthy` と誤判定され、輻輳と低帯域が同時に起きたときに原因が隠れる様子を確認できます。
3. Step 2 の `min(storage_cap_gbps, writers * per_writer_gbps)` から `min(...)` を外して `writers * per_writer_gbps` だけにすると、`writers=32` で非現実的な `1.40 s` が出ることを確認します。

## チェックリスト

- [ ] `ranks=1, 2, 4, 8, 64` に対する `algbw` と `busbw` の関係を確認した
- [ ] `optics_vs_pfc` で物理層エラーが PFC より優先される理由を説明できる
- [ ] `writers=12` 以降でチェックポイント時間が `4.00 s` に張り付くことを確認した
- [ ] ローカル検証（Python 計算）と実機検証（`nccl-tests`, `ibstat`, `gdsio`）の違いを区別できる
