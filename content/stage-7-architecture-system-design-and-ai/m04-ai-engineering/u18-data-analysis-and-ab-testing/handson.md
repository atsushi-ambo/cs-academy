# Hands-on: A/B Experiment Audit Script

Time: about 20 minutes. Type every command yourself.

## Goal

Build a zero-dependency Python report that checks summary statistics on latency
logs, verifies a correlation, and audits an A/B test for significance and Sample
Ratio Mismatch (SRM).

## Step 1. Explore stdlib stats in the REPL

```bash
python3
```

```python
>>> import math, statistics
>>> data = [10, 12, 12, 14, 502]
>>> statistics.fmean(data), statistics.median(data)
(110.0, 12)
>>> round(math.erfc(1.96 / math.sqrt(2)), 4)
0.05
```

Type `exit()` to leave.

## Step 2. Create a workspace folder

```bash
mkdir -p ~/cs-academy-work/s7-ab-audit
cd ~/cs-academy-work/s7-ab-audit
git init
```

## Step 3. Write `audit.py`

Create `audit.py`:

```python
import math
import statistics

latencies = [10, 12, None, float("nan"), 12, 14, 502]
clean = [
    float(x) for x in latencies
    if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)
]
print(f"count={len(clean)} dropped={len(latencies) - len(clean)}")
print(f"mean={statistics.fmean(clean):.2f} median={statistics.median(clean):.2f}")

c_conv, c_n = 100, 1000
t_conv, t_n = 130, 1000
p_c, p_t = c_conv / c_n, t_conv / t_n
p_pool = (c_conv + t_conv) / (c_n + t_n)
se = math.sqrt(p_pool * (1 - p_pool) * (1 / c_n + 1 / t_n))
z = (p_t - p_c) / se
p_val = math.erfc(abs(z) / math.sqrt(2))

exp = (c_n + t_n) * 0.5
chi2 = ((c_n - exp) ** 2 + (t_n - exp) ** 2) / exp
print(f"lift={p_t - p_c:.4f} z={z:.3f} p={p_val:.4f} srm_chi2={chi2:.2f}")
```

Run it:

```bash
python3 audit.py
```

Expected output:

```text
count=5 dropped=2
mean=110.00 median=12.00
lift=0.0300 z=2.103 p=0.0355 srm_chi2=0.00
```

## Step 4. Commit your work

```bash
git add audit.py
git commit -m "Add stdlib A/B test and latency audit script"
```

## セルフチェック（日本語）

- [ ] `python3 audit.py` の出力が上の期待結果と一致することを確認した。
- [ ] 外れ値 `502` が平均値を押し上げ、中央値は変わらないことを確認した。
- [ ] `p値` が「施策が効く確率」ではないことを自分の言葉で説明できる。
- [ ] SRM異常（例: 50/50割当で 5400 vs 4600）が出たら有意差より先に計測不備を疑うべき理由を説明できる。
