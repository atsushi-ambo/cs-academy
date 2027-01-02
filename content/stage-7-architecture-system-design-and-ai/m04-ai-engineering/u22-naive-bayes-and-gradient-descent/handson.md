# Terminal Lab: Underflow, Smoothing, and Gradient Divergence

ターミナルで `python3` を使い、(1) 確率の掛け算がアンダーフローする瞬間、(2) 学習率 `lr` の違いによる収束と発散、(3) 確率クリッピングの有無を直接観察します。

## Step 1: Watch raw probability multiplication underflow vs log-space

```sh
python3 - <<'EOF'
import math

raw = 1.0
log_sum = 0.0
for step in range(1, 350):
    raw *= 0.1
    log_sum += math.log(0.1)
    if step in (10, 100, 300, 325, 340):
        print(f"tokens={step:>3}  raw={raw:.3e}  log_sum={log_sum:.2f}")
EOF
```

期待される観察ポイント:
- `tokens=325` 付近で `raw` が完全に `0.000e+00` に潰れる（アンダーフロー）一方、`log_sum` は滑らかな負の有限値として保たれ続けます。

## Step 2: Run Naive Bayes and Gradient Descent convergence vs divergence

```sh
python3 - <<'EOF'
import math

def gd(xs, ys, lr, steps):
    n = len(xs)
    w, b = 0.0, 0.0
    for _ in range(steps):
        dw = (2 / n) * sum((w * x + b - y) * x for x, y in zip(xs, ys))
        db = (2 / n) * sum((w * x + b - y) for x, y in zip(xs, ys))
        w -= lr * dw
        b -= lr * db
    return round(w, 6), round(b, 6)

xs, ys = [0, 1, 2, 3], [1, 3, 5, 7]
print("lr=0.05 (500 steps):", gd(xs, ys, 0.05, 500))
print("lr=0.001 (50 steps):", gd(xs, ys, 0.001, 50))
print("lr=0.25 (15 steps): ", gd(xs, ys, 0.25, 15))

eps = 1e-12
for y, p in [(1, 0.99), (1, 0.5), (1, 0.01), (1, 0.0)]:
    pc = min(max(p, eps), 1.0 - eps)
    loss = -(y * math.log(pc) + (1.0 - y) * math.log(1.0 - pc))
    print(f"y={y}, p={p:<4} -> bce={loss:.6f}")
EOF
```

## Step 3: 壊して観察する（Break and observe）

1. Step 2 の `gd` で `w -= lr * dw` / `b -= lr * db` を `+=`（勾配上昇）に変えて `lr=0.05, steps=20` で実行し、`(w, b)` が正解 `(2.0, 1.0)` から爆発して遠ざかる様子を確認してください。
2. Step 2 の `eps = 1e-12` を `eps = 0.0` に変えて実行し、`p = 0.0` の行で `ValueError: math domain error` が発生することを確認してください。
3. Step 2 の `gd(xs, ys, 0.25, 15)` で `lr` を少しずつ下げて（`0.20`, `0.15`, `0.10`）、収束と発散の境界を探ってみてください。

## Checklist

- [ ] `tokens=325` 付近で生確率が `0.0` にアンダーフローし、`log_sum` が有限のまま残ることを確認した。
- [ ] `lr=0.05` で `(w, b)` が `(2.0, 1.0)` に収束し、`lr=0.25` で発散することを確認した。
- [ ] 「壊して観察する」で勾配上昇バグと `math.log(0.0)` エラーを再現した。
- [ ] なぜ確率クリッピング `eps=1e-12` が必要か自分の言葉で説明できる。
