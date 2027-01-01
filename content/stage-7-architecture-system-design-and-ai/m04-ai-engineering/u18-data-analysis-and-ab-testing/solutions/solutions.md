# Solutions and Explanations

## 1. `summarize_metric`

```python
def summarize_metric(values, trim_fraction=0.1):
    import math
    import statistics

    if not (0.0 <= trim_fraction < 0.5):
        raise ValueError("invalid trim_fraction")

    clean = [
        float(x)
        for x in values
        if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
    ]
    if not clean:
        raise ValueError("no valid values")

    s = sorted(clean)
    n = len(s)
    k = int(n * trim_fraction)
    trimmed = s[k:n - k] if (k > 0 and 2 * k < n) else s
    std = statistics.stdev(s) if n >= 2 else 0.0

    return {
        "count": n,
        "dropped": len(values) - n,
        "mean": round(statistics.fmean(s), 4),
        "median": round(statistics.median(s), 4),
        "trimmed_mean": round(statistics.fmean(trimmed), 4),
        "std": round(std, 4),
    }
```

- Excludes `None`, booleans, non-numeric items, and `NaN`/`Inf` while recording how many were dropped.
- Guarding `2 * k < n` prevents slicing to an empty list on small datasets.

## 2. `pearson_correlation`

```python
def pearson_correlation(xs, ys):
    import math

    if len(xs) != len(ys):
        raise ValueError("mismatched lengths")

    def is_valid(val):
        return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)

    pairs = [(float(x), float(y)) for x, y in zip(xs, ys) if is_valid(x) and is_valid(y)]
    if len(pairs) < 2:
        raise ValueError("need at least two valid pairs")

    mx = sum(x for x, _ in pairs) / len(pairs)
    my = sum(y for _, y in pairs) / len(pairs)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    var_x = sum((x - mx) ** 2 for x, _ in pairs)
    var_y = sum((y - my) ** 2 for _, y in pairs)
    den = math.sqrt(var_x * var_y)
    if den == 0.0:
        raise ValueError("zero variance")
    return round(num / den, 4)
```

- Drops any pair containing an invalid entry so alignment between `xs` and `ys` is preserved.
- Zero-variance variables have undefined correlation and raise `ValueError`.

## 3. `ab_test_summary`

```python
def ab_test_summary(control_conv, control_n, treat_conv, treat_n, expected_treat_share=0.5, alpha=0.05):
    import math

    if control_n <= 0 or treat_n <= 0:
        raise ValueError("sample sizes must be positive")
    if not (0 <= control_conv <= control_n) or not (0 <= treat_conv <= treat_n):
        raise ValueError("conversion counts out of range")
    if not (0.0 < expected_treat_share < 1.0) or not (0.0 < alpha < 1.0):
        raise ValueError("invalid share or alpha")

    p_c = control_conv / control_n
    p_t = treat_conv / treat_n
    diff = p_t - p_c
    p_pool = (control_conv + treat_conv) / (control_n + treat_n)
    se = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / control_n + 1.0 / treat_n))
    if se == 0.0:
        z = 0.0
        p_value = 1.0
    else:
        z = diff / se
        p_value = math.erfc(abs(z) / math.sqrt(2.0))

    total = control_n + treat_n
    exp_t = total * expected_treat_share
    exp_c = total * (1.0 - expected_treat_share)
    srm_chi2 = ((treat_n - exp_t) ** 2 / exp_t) + ((control_n - exp_c) ** 2 / exp_c)
    srm_alert = srm_chi2 > 6.635
    significant = (p_value < alpha) and not srm_alert

    return {
        "control_rate": round(p_c, 4),
        "treat_rate": round(p_t, 4),
        "lift": round(diff, 4),
        "z_score": round(z, 4),
        "p_value": round(p_value, 4),
        "srm_chi2": round(srm_chi2, 4),
        "srm_alert": srm_alert,
        "significant": significant,
    }
```

- Uses `math.erfc(abs(z) / math.sqrt(2.0))` for the exact two-sided normal tail probability with no external libraries.
- Blocks `significant = True` whenever an SRM alert fires (`chi2 > 6.635`).
