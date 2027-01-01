"""Exercises for "Data analysis, summary statistics, and A/B testing".

Replace each `raise NotImplementedError` with your solution.
"""


def summarize_metric(values, trim_fraction=0.1):
    """Clean numeric `values` and return robust summary statistics.

    Drop None, booleans, non-numeric items, and non-finite floats (NaN/Inf).
    Raise ValueError if `trim_fraction` is not in [0.0, 0.5) or no valid values remain.
    Compute k = int(n * trim_fraction); trim slice is sorted_vals[k:n - k] when k > 0 and 2 * k < n.
    Round float stats to 4 decimals. Return:
    {"count": int, "dropped": int, "mean": float, "median": float, "trimmed_mean": float, "std": float}.
    Use 0.0 for std when count < 2.

    >>> summarize_metric([10, 12, None, 12, 14, 502], trim_fraction=0.2)
    {'count': 5, 'dropped': 1, 'mean': 110.0, 'median': 12.0, 'trimmed_mean': 12.6667, 'std': 219.1392}
    """
    raise NotImplementedError


def pearson_correlation(xs, ys):
    """Compute Pearson correlation r between paired sequences `xs` and `ys`, rounded to 4 decimals.

    Raise ValueError if lengths differ. Drop any pair where either value is None,
    bool, non-numeric, or non-finite. Raise ValueError if fewer than 2 valid pairs
    remain or either variable has zero variance.

    >>> pearson_correlation([1, 2, 3, 4], [2, 4, 6, 8])
    1.0
    """
    raise NotImplementedError


def ab_test_summary(control_conv, control_n, treat_conv, treat_n, expected_treat_share=0.5, alpha=0.05):
    """Summarize a two-arm A/B conversion test with a Sample Ratio Mismatch (SRM) guard.

    Validate: control_n > 0, treat_n > 0, 0 <= control_conv <= control_n,
    0 <= treat_conv <= treat_n, 0 < expected_treat_share < 1, 0 < alpha < 1 (else ValueError).
    Use pooled two-proportion z-score and two-sided p-value via math.erfc.
    If se == 0.0, set z = 0.0 and p_value = 1.0.
    SRM chi-square checks observed counts against expected_treat_share; srm_alert = srm_chi2 > 6.635.
    significant = (p_value < alpha) and not srm_alert.
    Round rates, lift, z_score, p_value, and srm_chi2 to 4 decimals.

    >>> ab_test_summary(100, 1000, 130, 1000)["significant"]
    True
    """
    raise NotImplementedError
