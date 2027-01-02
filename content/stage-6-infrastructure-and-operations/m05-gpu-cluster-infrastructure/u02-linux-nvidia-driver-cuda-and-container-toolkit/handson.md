# Terminal Lab: Layered GPU Triage, CUDA Compatibility, and NUMA Pairing

このハンズオンでは、Mac / Linux のローカル環境で**CUDA互換性判定・ボトムアップ切り分け・GPU-NIC NUMAマッチング**をPythonで検証します。実機GPUがなくても論理と診断手順を確認できます。

## 何がローカルで動かせ、何が実機必須か

| 項目 | Mac / Linux ローカル環境 | 実機 Linux GPU ノード |
| --- | --- | --- |
| `uname -r` / OS環境確認 | 実行可能（Macは `Darwin`） | Linuxカーネル版を確認（DKMS対象） |
| CUDA `(major, minor)` 互換性マトリクス判定 | 実行可能（Python 3） | 実ドライバ＋CUDAコンテナで検証 |
| レイヤー別GPU障害トリアージ・NUMAマッチング | 実行可能（模擬チェック辞書） | `lspci`, `lsmod`, `mokutil`, `nvidia-smi` |
| `systemctl status nvidia-persistenced` / CDI実行 | Linux VM・実機のみ（Mac不可） | 実機 GPU ノード + Container Toolkit 必須 |

## Step 1: ローカルのカーネル・Python情報を確認する

```sh
uname -s -r -m
python3 --version
```

Mac では `Darwin` が返り、`lspci` や `nvidia-smi`、`systemd` は利用できません。実機 Linux GPU ノードで実行する代表的な確認コマンド（参考・読み取り専用）は以下の通りです。

```text
lspci -nn | grep -i nvidia
lsmod | grep nvidia
uname -r
nvidia-smi
```

## Step 2: CUDA互換性・トリアージ・NUMAペアリングを実行する

```sh
python3 - <<'EOF'
def check_cuda_compatibility(driver_max_cuda, container_cuda, forward_compat=False):
    if driver_max_cuda >= container_cuda:
        return True
    return bool(forward_compat and driver_max_cuda[0] == container_cuda[0])

def triage_missing_gpu(checks):
    layers = [
        ("pcie_visible", "hardware_or_bios"),
        ("kernel_module_loaded", "kernel_driver_mismatch"),
        ("secure_boot_ok", "module_signing"),
        ("nvidia_smi_ok", "driver_runtime"),
        ("container_toolkit_ok", "container_runtime"),
        ("cuda_smoke_ok", "cuda_compatibility"),
    ]
    for key, label in layers:
        if not checks.get(key, False):
            return label
    return "healthy"

print("12.4 vs 12.6 (no fwd):", check_cuda_compatibility((12, 4), (12, 6), False))
print("12.4 vs 12.6 (fwd):   ", check_cuda_compatibility((12, 4), (12, 6), True))
print("12.4 vs 13.0 (fwd):   ", check_cuda_compatibility((12, 4), (13, 0), True))
print("triage (partial):     ", triage_missing_gpu({"pcie_visible": True, "kernel_module_loaded": True}))
EOF
```

期待出力：

```text
12.4 vs 12.6 (no fwd): False
12.4 vs 12.6 (fwd):    True
12.4 vs 13.0 (fwd):    False
triage (partial):      module_signing
```

## Step 3: 壊して観察する

1. `check_cuda_compatibility` の `driver_max_cuda[0] == container_cuda[0]` 条件を削り、`12.4 vs 13.0 (fwd)` が危険な `True` になることを観察してください。
2. `triage_missing_gpu` に `{"pcie_visible": True, "kernel_module_loaded": True, "secure_boot_ok": True, "nvidia_smi_ok": True, "container_toolkit_ok": True, "cuda_smoke_ok": True}` を渡して `"healthy"` を確認した後、`"pcie_visible"` を `False` に変えて上位が全部 `True` でも `"hardware_or_bios"` が返ることを確認してください。
3. Python対話環境で `"12.10" >= "12.4"` と `(12, 10) >= (12, 4)` を比較し、文字列比較の落とし穴を確認してください。

## チェックリスト

- [ ] `12.4 vs 12.6` が `forward_compat` の有無で `False` / `True` に切り替わった。
- [ ] `12.4 vs 13.0` が `forward_compat=True` でも `False` になった。
- [ ] Mac ローカル検証と実機 Linux GPU ノード検証の境界を説明できる。
- [ ] 「壊して観察する」で最下層 `pcie_visible: False` が優先されることを確認した。
