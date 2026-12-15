# Hands-on · build a quick capacity budget

This is optional. Run Python 3 in your terminal to estimate QPS, 5-year storage, and cache RAM for a 10M DAU service.

```sh
python3 -c '
dau = 10_000_000
reads_per_user = 20
writes_per_user = 2
read_qps = (dau * reads_per_user) / 86_400
write_qps = (dau * writes_per_user) / 86_400
storage_tb_5y = (dau * writes_per_user * 500 * 365 * 5 * 3) / 1e12
print(f"read_qps={read_qps:.0f} peak={read_qps*2.5:.0f}")
print(f"write_qps={write_qps:.0f}")
print(f"storage_5y_3x_tb={storage_tb_5y:.1f} TB")
'
```

Expect roughly `read_qps=2315`, `peak=5787`, `write_qps=231`, and `storage_5y_3x_tb=54.8 TB`.

- [ ] Run the snippet and verify the numbers.
- [ ] Change `500` bytes per record to `5_000` bytes and see how storage jumps past 500 TB.
