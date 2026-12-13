# Hands-on · compare row vs columnar compression and scans

This is optional. Run a small Python script in your terminal to inspect columnar transposition, RLE compression ratio, and pruned aggregation.

```sh
python3 - <<'EOF'
rows = [
    {"date": "2026-01-01", "country": "JP", "amount": 120, "note": "order-a"},
    {"date": "2026-01-01", "country": "JP", "amount": 80, "note": "order-b"},
    {"date": "2026-01-01", "country": "US", "amount": 50, "note": "order-c"},
    {"date": "2026-01-02", "country": "JP", "amount": 200, "note": "order-d"},
]

cols = {k: [r[k] for r in rows] for k in ("date", "country", "amount", "note")}
runs = []
for v in cols["date"]:
    if runs and runs[-1][0] == v:
        runs[-1] = (v, runs[-1][1] + 1)
    else:
        runs.append((v, 1))

jp_total = sum(a for c, a in zip(cols["country"], cols["amount"]) if c == "JP")
print("date RLE:", runs)
print("JP total:", jp_total)
EOF
```

Expect:

```text
date RLE: [('2026-01-01', 3), ('2026-01-02', 1)]
JP total: 400
```

- [ ] Run the script and verify `date RLE` compresses 4 entries into 2 runs.
- [ ] Sort `rows` by `("country", "date")` before transposing and check how `country` RLE changes.
- [ ] Notice that `jp_total` never touches the `date` or `note` columns.
