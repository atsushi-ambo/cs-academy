# Linux GPU Node Setup: PCIe, NUMA, NVIDIA Driver, CUDA, and Container Toolkit

ベアメタルにLinuxが起動したあと、実際にコンテナからGPUを使って分散学習を走らせるまでには、複数の層を正しく積み上げる必要があります。本ユニットでは、NVIDIA公式ドキュメントおよびLinuxの標準アーキテクチャに基づき、**PCIe / NUMA / IOMMU → カーネルモジュール・Secure Boot → ホストドライバ → CUDA互換性 → Container Toolkit / CDI** の全層を体系的に理解し、切り分けと自動化ができる状態を目指します。

## 1. ハードウェアトポロジー：PCIe・NUMA・IOMMU

マルチソケットGPUサーバーでは、CPUソケットごとにローカルメモリとPCIeルートコンプレックスが分かれる **NUMA（Non-Uniform Memory Access）** 構成をとります。GPUと高速NIC（InfiniBand / RoCE）を通信させるとき、**同じNUMAノード上のペア**を使えばPCIeスイッチ内やローカル経路で完結しますが、別ソケットへまたぐとCPU間インターコネクトを経由してレイテンシと帯域が悪化します。

```text
  [ CPU Socket 0 / NUMA 0 ] <=== Inter-Socket Link ===> [ CPU Socket 1 / NUMA 1 ]
        |           |                                         |           |
   +----v----+ +----v----+                               +----v----+ +----v----+
   |  gpu0   | |  eth0   |  (local: optimal)             |  gpu1   | |  eth1   |
   +---------+ +---------+                               +---------+ +---------+
        PCIe Bus / IOMMU                                      PCIe Bus / IOMMU
```

- **PCIe（Peripheral Component Interconnect Express）**：Linuxカーネルが起動時にバス上のGPUやNICを列挙します（`lspci -nn | grep -i nvidia`）。そもそもPCIeで見えない場合はドライバ以前（物理装着・ライザーカード・BIOS設定・電源供給）の問題です。
- **IOMMU**：デバイスのDMA（Direct Memory Access）をアドレス変換・隔離する機構です。仮想化や安全なデバイス割り当てに重要です。
- **NUMAアフィニティ**：`match_gpu_nic_numa` のように各GPUと**同一NUMA上の未使用NIC**を1対1で決定論的にペアリングすることで、通信のボトルネックを防ぎます。

## 2. NVIDIAドライバ層：カーネルモジュール・DKMS・Secure Boot

NVIDIAホストドライバは「ユーザー空間ライブラリ」と「Linuxカーネルモジュール（`nvidia` / `nvidia_uvm` / `nvidia_drm`）」の2つから成ります。運用現場でよく発生する停止要因は次の3つです。

1. **カーネル更新後のモジュール欠落（`kernel_driver_mismatch`）**
   `apt` や `dnf` でLinuxカーネルが更新されて `uname -r` が変わると、古いカーネル向けにビルドされた `nvidia.ko` が読み込めなくなります。**DKMS（Dynamic Kernel Module Support）** を有効にしておくと、カーネル更新時に自動で再ビルドが走ります。
2. **Secure Boot による未署名モジュール拒否（`module_signing`）**
   UEFI Secure Boot が有効な環境では、信頼された鍵で署名されていないカーネルモジュールの `modprobe` が拒否されます。MOK（Machine Owner Key）を登録して署名するか、ディストリビューションの署名済みパッケージを利用します。
3. **初期化遅延（Persistence Mode）**
   短いGPUジョブを繰り返し実行すると、毎回のドライバ初期化がオーバーヘッドになります。**Persistence Mode**（`nvidia-persistenced`）を有効にしておくと、ジョブ間でもドライバ状態を保持できます。

## 3. CUDA互換性マトリクスと Forward Compatibility

コンテナ型GPU運用では、**ホスト側がドライバ（最大サポートCUDA版 `driver_max_cuda`）**を提供し、**コンテナイメージ側が CUDA Toolkit のユーザー空間ライブラリ（`container_cuda`）**を持ちます。

| ケース | `driver_max_cuda` | `container_cuda` | `forward_compat` | 互換性 |
| --- | --- | --- | --- | --- |
| 通常（Minor互換） | `(12, 4)` | `(12, 2)` | `False` | True（ドライバが上位） |
| ドライバが古い（通常） | `(12, 4)` | `(12, 6)` | `False` | False |
| Forward Compat 利用 | `(12, 4)` | `(12, 6)` | `True` | True（同一メジャー 12） |
| メジャー版が違う | `(12, 4)` | `(13, 0)` | `True` | False（メジャー不一致） |

```python
# 文字列比較は危険: "12.10" >= "12.4" は False になる！
# 必ず (major, minor) の整数タプルで比較する:
(12, 10) >= (12, 4)  # -> True
```

> **重要**：**Forward Compatibility** は「同一CUDAメジャーバージョン内」で、コンテナ側に互換パッケージを同梱した場合にのみ新しいマイナーCUDAを動かせる仕組みです。メジャーバージョンをまたぐ場合（例：12.x → 13.x）はホストドライバのアップグレードが必須です。

## 4. NVIDIA Container Toolkit と CDI

通常のLinuxコンテナは隔離されているため、ホストの `/dev/nvidia*` デバイスノードやドライバの共有ライブラリを参照できません。**NVIDIA Container Toolkit** は containerd・Docker・CRI-O などのランタイムにフックまたは仕様を提供し、必要なデバイスとライブラリだけを安全にコンテナ内へマウントします。

近年は **CDI（Container Device Interface）** が標準仕様として普及しています。CDIを使うとランタイム固有のフック設定への依存を減らし、JSON/YAMLのデバイス記述ファイル（例：`/etc/cdi/nvidia.yaml`）で一貫してGPUを公開できます。

```text
  [ Container Image: App + CUDA Toolkit ]
                    |
                    v
  [ Container Runtime (containerd / Docker / CRI-O) ]
       + NVIDIA Container Toolkit / CDI spec
                    |
                    v
  [ Host: nvidia-smi / User-space Driver Libs ]
                    |
                    v
  [ Linux Kernel: nvidia.ko (DKMS / Secure Boot signed) ]
                    |
                    v
  [ Hardware: PCIe / NUMA / IOMMU / Physical GPU ]
```

## 5. ボトムアップ切り分け（Layered Triage）

「コンテナでCUDAが動かない」という報告を受けたとき、上から手当たり次第にイメージを書き換えるのは悪手です。**下の層が壊れている限り、上の層は絶対に動きません。** 本ユニットの `triage_missing_gpu` では、次の順序で最初に失敗した層を返します。

1. `pcie_visible` → `hardware_or_bios`（`lspci` にGPUが出ない）
2. `kernel_module_loaded` → `kernel_driver_mismatch`（`lsmod` に `nvidia` がない）
3. `secure_boot_ok` → `module_signing`（署名エラーでロード拒否）
4. `nvidia_smi_ok` → `driver_runtime`（ホストで `nvidia-smi` が失敗）
5. `container_toolkit_ok` → `container_runtime`（コンテナ内からGPUが見えない）
6. `cuda_smoke_ok` → `cuda_compatibility`（最小CUDAテストが失敗）
7. すべて `True` → `"healthy"`

辞書にキーが欠落している場合（未実行のチェックなど）は、`checks.get(key, False)` で安全に `False`（未検証／失敗）として扱います。

## よくあるミスと注意点

1. **文字列でCUDAバージョンを比較する**：`"12.10" >= "12.4"` は辞書順比較で `False` になります。必ず `(12, 10)` の整数タプルを使います。
2. **Forward Compatibility でメジャー版を無視する**：`forward_compat=True` でも `(12, 4)` ドライバ上で `(13, 0)` コンテナは動きません。`driver_max_cuda[0] == container_cuda[0]` が必須です。
3. **切り分けの順序を逆にする**：`pcie_visible` が `False` なのに Container Toolkit を再インストールしても解決しません。
4. **NUMAマッチング時のNIC重複割り当て**：既に別のGPUへ割り当てたNICを `used` セットで管理しないと、複数GPUが1枚のNICに集中します。

## ポイント要約（日本語）

- **PCIe / NUMA / IOMMU** はGPUノード最下層の土台。同一NUMAのGPUとNICをペアリングしてクロスソケット通信を避ける。
- **カーネルモジュール不整合（DKMS）** と **Secure Boot署名拒否（MOK）** は、ホストドライバ障害の典型原因。
- **CUDA互換性**は整数タプル `(major, minor)` で比較し、Forward Compatibility は**同一メジャー内**のみ有効。
- **Container Toolkit / CDI** により、ホストドライバをコンテナイメージに含めずにGPUを安全に公開する。
- **切り分けは下から順番に**：`hardware_or_bios` → `kernel_driver_mismatch` → `module_signing` → `driver_runtime` → `container_runtime` → `cuda_compatibility` → `healthy`。
