# Machine learning fundamentals: splits, loss, and evaluation

> Reference sheet. Learn step by step in `steps.yaml`, then review this page.

## Splits and data leakage

Keep three splits separate: **train** (fit parameters), **validation** (tune thresholds/`k`), and **test** (final untouched check). For timestamped logs, sort chronologically and check zero ID overlap across splits.

```text
oldest ────────────────────────────────────────────────> newest
[     train (70%)     ][ val (15%) ][ test (15%) ]
                       ^ train_ids & (val_ids | test_ids) == set()
```

Shared IDs or future labels cause **data leakage**: inflated offline metrics that collapse in production.

## Loss and one gradient descent step

For `y_hat = w * x + b`, **MSE** averages squared residuals:
- `MSE = sum((y_hat - y) ** 2) / n`
- `dw = (2 / n) * sum((y_hat - y) * x)`, `db = (2 / n) * sum(y_hat - y)`
- Update: `w -= lr * dw`, `b -= lr * db`

### Worked trace

With `xs = [1.0, 2.0]`, `ys = [3.0, 5.0]`, `w = 1.0`, `b = 0.0`, `lr = 0.1`:
- Errors `(pred - y)`: `-2.0`, `-3.0` -> `MSE = (4 + 9) / 2 = 6.5`.
- Gradients: `dw = -8.0`, `db = -5.0`.
- New weights: `w = 1.8`, `b = 0.5`, dropping loss from `6.5` toward `0.0`.

## k-NN and threshold classification

- **k-NN**: rank training points by squared distance `(x1 - x2)**2 + (y1 - y2)**2`, take the top `k` majority label.
- **Thresholding**: predict `1` if `score >= threshold` else `0`. Lowering threshold raises recall and risks lower precision.

## Confusion matrix and bias-variance

| Metric | Formula | Purpose |
| --- | --- | --- |
| Accuracy | `(tp + tn) / total` | Overall hit rate (misleads under imbalance) |
| Precision | `tp / (tp + fp)` | Accuracy of positive predictions |
| Recall | `tp / (tp + fn)` | Coverage of actual positives |
| F1 | `2 * P * R / (P + R)` | Harmonic mean of P and R |

| Regime | Train loss | Val loss | Action |
| --- | --- | --- | --- |
| High bias (underfit) | High | High | Add features / capacity |
| Balanced | Low | Low | Run final test check |
| High variance (overfit) | Very low | High | Regularize / more data |

Common mistakes: tuning thresholds on `test`, trusting accuracy on imbalanced data, or setting `lr` so large loss diverges.

## ポイント要約（日本語）

- **分割とリーク防止**: 時系列順に train / val / test を分割し、ID 重複を機械的に検査する。
- **損失と勾配降下**: MSE と勾配 `dw`, `db` から学習率 `lr` だけ逆向きに更新する。
- **分類評価**: 不均衡データでは accuracy だけでなく precision・recall・F1 を見る。
- **過学習の診断**: train/val の損失差で高バイアスと高バリアンスを見分ける。
