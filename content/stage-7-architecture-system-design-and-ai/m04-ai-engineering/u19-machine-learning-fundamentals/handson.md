# Hands-on: Splits, gradient descent, and evaluation metrics

Time: about 20 minutes. Run every experiment in pure Python 3.

## Goal

Trace a chronological split with leakage detection, execute five gradient descent steps on a tiny linear regression problem, run a 3-NN vote, and inspect how a decision threshold moves precision and recall.

## Step 1. Chronological split and leakage check

```sh
python3 - <<'PY'
records = [
    {"id": "u4", "ts": 4},
    {"id": "u1", "ts": 1},
    {"id": "u2", "ts": 2},
    {"id": "u1", "ts": 3},
    {"id": "u5", "ts": 5},
]
ordered = sorted(records, key=lambda r: (r["ts"], r["id"]))
train = ordered[:3]
eval_set = ordered[3:]
leaked = sorted({r["id"] for r in train} & {r["id"] for r in eval_set})
print("train ids:", [r["id"] for r in train])
print("eval ids:", [r["id"] for r in eval_set])
print("leaked:", leaked)
PY
```

Expected output:

```text
train ids: ['u1', 'u2', 'u1']
eval ids: ['u4', 'u5']
leaked: []
```

Try changing `"ts": 3` on the duplicate `"u1"` record to `"ts": 5` so it lands in `eval_set`, and confirm `leaked` becomes `['u1']`.

## Step 2. Five gradient descent steps on MSE

```sh
python3 - <<'PY'
xs = [1.0, 2.0, 3.0]
ys = [3.0, 5.0, 7.0]
w, b, lr = 0.0, 0.0, 0.05

for step in range(1, 6):
    errs = [w * x + b - y for x, y in zip(xs, ys)]
    mse = sum(e * e for e in errs) / len(xs)
    dw = (2 / len(xs)) * sum(e * x for e, x in zip(errs, xs))
    db = (2 / len(xs)) * sum(errs)
    w -= lr * dw
    b -= lr * db
    print(f"step={step} mse={mse:.3f} w={w:.3f} b={b:.3f}")
PY
```

Expected trend: `mse` falls sharply on every step as `w` climbs toward `2.0` and `b` toward `1.0`. Now try raising `lr = 0.5` and watch `mse` explode instead of shrink.

## Step 3. Threshold sweep and 3-NN vote

```sh
python3 - <<'PY'
y_true = [1, 0, 1, 0, 1, 0]
scores = [0.85, 0.62, 0.48, 0.25, 0.71, 0.10]

for th in (0.4, 0.6, 0.8):
    y_pred = [1 if s >= th else 0 for s in scores]
    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))
    fp = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))
    fn = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    print(f"th={th} tp={tp} fp={fp} fn={fn} P={prec:.2f} R={rec:.2f}")
PY
```

Expected output:

```text
th=0.4 tp=3 fp=1 fn=0 P=0.75 R=1.00
th=0.6 tp=2 fp=1 fn=1 P=0.67 R=0.67
th=0.8 tp=1 fp=0 fn=2 P=1.00 R=0.33
```

## セルフチェック（日本語）

- [ ] 時系列順の分割で `u1` を評価側へ動かしたとき、`leaked: ['u1']` と検出できることを確認した。
- [ ] `lr=0.05` では損失が単調に減り、`lr=0.5` では発散することを観察した。
- [ ] しきい値を上げると precision が上がり recall が下がるトレードオフを実測できた。
