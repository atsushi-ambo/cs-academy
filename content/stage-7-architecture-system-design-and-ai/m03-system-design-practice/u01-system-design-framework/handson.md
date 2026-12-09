# Hands-on · quick capacity calculator in Python

This is optional. Run Python 3 in your terminal to estimate traffic and storage for a 10M DAU application.

```sh
python3 -c '
import math
dau = 10_000_000
avg_qps = (dau * 20) / 86_400
peak_qps = avg_qps * 3
storage_tb_5y = (dau * 2 * 500 * 365 * 5) / 1_000_000_000_000
print(f"avg_qps={avg_qps:.1f} peak_qps={peak_qps:.1f} servers={math.ceil(peak_qps / 500)} storage_5y_tb={storage_tb_5y:.2f}")
'
```

Expect output close to:

```text
avg_qps=2314.8 peak_qps=6944.4 servers=14 storage_5y_tb=18.25
```

Try changing `dau` to `100_000_000` and notice how `servers` and `storage_5y_tb` scale linearly.

- [ ] Run the one-liner and check the printed QPS, server count, and 5-year storage.
- [ ] Re-run with `dau = 100_000_000` and note which component becomes a bottleneck first.
