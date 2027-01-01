# Data analysis, summary statistics, and A/B testing

> Reference sheet. Step through `steps.yaml` first; all code uses Python stdlib (`math`, `statistics`).

## Cleaning numeric telemetry

Telemetry mixes valid numbers with `None`, `NaN`, `Inf`, and stray booleans. Filter explicitly and count dropped points—never fill missing latency with `0`:

```python
clean = [float(x) for x in raw if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)]
```

## Mean, median, trimmed mean, and spread

| Metric | Outlier sensitivity | Meaning |
| --- | --- | --- |
| Mean (`fmean`) | High | Arithmetic center |
| Median (`median`) | Low | Middle value (50th percentile) |
| Trimmed mean | Low | Mean after dropping top/bottom fraction |
| Std dev (`stdev`) | High | Spread around the mean |

Example: `[10, 12, 12, 14, 502]` → mean `110.0`, median `12.0`, 20% trimmed mean `12.6667`.

## Pearson correlation

**Pearson correlation** `r` (`-1` to `+1`) measures **linear** association only: `+1` rises together, `0` means no linear trend (curves can still hide here), `-1` moves oppositely. Correlation never proves causation.

## A/B testing: z-score and p-value

```text
p_pool = (c_c + c_t) / (n_c + n_t)
se     = sqrt(p_pool * (1 - p_pool) * (1/n_c + 1/n_t))
z      = (p_t - p_c) / se
p_val  = erfc(|z| / sqrt(2))   # two-sided
```

Worked trace: control `100/1000` (10%) vs treatment `130/1000` (13%) → `p_pool = 0.115`, `z = 2.1027`, `p_val = 0.0355` (< 0.05).

A **p-value** is the probability of a difference at least this extreme *if no true effect exists*—**not** the probability that the treatment works.

## Common A/B test mistakes

- **Peeking**: stopping early when `p < 0.05` inflates false positives.
- **SRM**: unequal split (`chi2 > 6.635`, p < 0.01) means broken randomization or logging—halt readout.
- **Simpson's paradox**: an overall win can reverse in every segment when traffic mix differs.

## ポイント要約（日本語）

- **前処理**: `None`・`bool`・`NaN`/`Inf`を明示的に除外し件数を記録する。
- **代表値**: 外れ値がある分布では平均だけでなく中央値・トリム平均・標準偏差を併用する。
- **相関**: ピアソン相関は線形関係のみを示し、因果関係は保証しない。
- **A/Bテスト**: zスコア・p値に加え、**ピーキング**・**SRM**・**シンプソンのパラドックス**を必ず確認する。
