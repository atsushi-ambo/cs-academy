# Terminal Lab: Simulate GPU Thread Mapping, Tiling, and LLM Prefill/Decode

このハンズオンでは、GPUを搭載していないMac / Linuxのローカル環境でも、Python 3だけで**GPU内部の3つの重要メカニズム**を体験・検証します。

## 何がローカルで動かせ、何が実機GPU必須か

| 項目 | ローカル環境（CPUのみ可） | 実機 GPU 環境 |
| --- | --- | --- |
| 2Dスレッド座標 `(x, y)` と境界ガード検証 | 実行可能（Python 3） | 実際のCUDAカーネル内で数百万並列実行 |
| ぼかし処理の Naive vs Tiled 読み込み比較 | 実行可能（Python 3） | Shared Memory上の実測レイテンシ比較 |
| Prefill 並列波 vs Decode KV読み込み試算 | 実行可能（Python 3） | 実モデル推論での TTFT / TPS 計測 |
| `nvidia-smi` / CUDA デバイス確認 | 未搭載時はフォールバック表示 | VRAM・GPU-Util・電力をリアルタイム取得 |

## Step 1: 2Dグリッドから画素座標への割り当てと余剰スレッドを確認する

```sh
python3 - <<'EOF'
width, height = 10, 6
block_dim = (8, 4)
grid_x = (width + block_dim[0] - 1) // block_dim[0]
grid_y = (height + block_dim[1] - 1) // block_dim[1]

total_threads = grid_x * grid_y * block_dim[0] * block_dim[1]
valid_pixels = 0
for by in range(grid_y):
    for bx in range(grid_x):
        for ty in range(block_dim[1]):
            for tx in range(block_dim[0]):
                x = bx * block_dim[0] + tx
                y = by * block_dim[1] + ty
                if 0 <= x < width and 0 <= y < height:
                    valid_pixels += 1

print(f"grid=({grid_x}, {grid_y}), launched={total_threads}, valid={valid_pixels}, padding={total_threads - valid_pixels}")
EOF
```

期待出力：

```text
grid=(2, 2), launched=128, valid=60, padding=68
```

`60` ピクセルを処理するために `128` スレッドが起動され、`68` スレッドが境界ガードで安全に抜ける様子が分かります。

## Step 2: ぼかしタイリングで VRAM 読み込み削減率を比べる

```sh
python3 - <<'EOF'
def compare_blur(w, h, tw, th, r):
    naive = w * h * (2 * r + 1) ** 2
    tiled = 0
    for y0 in range(0, h, th):
        y1 = min(h, y0 + th)
        hy0, hy1 = max(0, y0 - r), min(h, y1 + r)
        for x0 in range(0, w, tw):
            x1 = min(w, x0 + tw)
            hx0, hx1 = max(0, x0 - r), min(w, x1 + r)
            tiled += (hx1 - hx0) * (hy1 - hy0)
    print(f"tile=({tw}x{th}), r={r}: naive={naive}, tiled={tiled}, reduction={round(naive / tiled, 2)}x")

for tile in (4, 8, 16):
    compare_blur(32, 32, tile, tile, 1)
EOF
```

タイルが大きいほど、境界（halo）が重複する割合が減るため `reduction` が大きくなることを確認できます（ただし実機では Shared Memory 容量の上限が制約になります）。

## Step 3: LLM の Prefill と Decode で KV 読み込み回数を比べる

```sh
python3 - <<'EOF'
prompt = 64
for out in (1, 16, 64):
    kv_reads = sum(prompt + k - 1 for k in range(1, out + 1))
    print(f"prompt={prompt}, out={out}: serial_steps={1 + out}, total_kv_reads={kv_reads}")
EOF
```

出力が長くなるほど直列ステップ数と KV キャッシュ読み込み総量が急増します。

## Step 4: GPU環境チェック（どのマシンでも安全に実行可能）

```sh
python3 - <<'EOF'
import shutil, subprocess

if shutil.which("nvidia-smi"):
    out = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.used,memory.total,utilization.gpu", "--format=csv,noheader"],
        capture_output=True, text=True, check=False,
    )
    print(out.stdout.strip() or out.stderr.strip())
else:
    print("No NVIDIA GPU detected (expected on CPU-only/Mac hosts).")

try:
    import torch
    print("PyTorch CUDA available:", torch.cuda.is_available())
except ImportError:
    print("PyTorch not installed; conceptual check: tensor.to('cuda' if available else 'cpu').")
EOF
```

PyTorchコードで実機GPUを使うときは、計算するテンソルとモデルが**同じデバイス**にあることを確認します（片方が `cpu`、もう片方が `cuda` だとエラーになります）。

## Step 5: 壊して観察する

1. Step 1 の境界ガード `if 0 <= x < width and 0 <= y < height:` を一時的に外して `valid_pixels` を数え、`128`（68個が範囲外アクセス）になってしまうことを確認してください。実機CUDAではこれが不正メモリアクセスや画像破壊の原因になります。
2. Step 2 の `hy0 = max(0, y0 - r)` から `max(0, ...)` を外し、`tiled` の値が実ピクセル数以上に水増しされる（負座標を数えてしまう）ことを観察してください。
3. Step 3 で `prompt = 512, out = 64` に変えてみてください。`prompt = 64, out = 64` と比べて KV 読み込み回数がどれだけ膨らむか確認できます。

## チェックリスト

- [ ] Step 1 で `launched=128, valid=60, padding=68` を確認した。
- [ ] Step 2 でタイルサイズを広げると `reduction` が改善する理由を説明できる。
- [ ] Step 3 で Prefill（並列）と Decode（直列＋KV読み込み増加）の違いを確認した。
- [ ] Step 4 で自分の環境が CPU-only か GPU 搭載かを安全に判定した。
- [ ] 「壊して観察する」で境界ガードと halo クランプを外した影響を確認した。
