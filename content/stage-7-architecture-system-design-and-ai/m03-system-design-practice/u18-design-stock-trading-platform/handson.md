# Hands-on · simulate price-time priority and a partial fill

This is optional. Run Python 3 in your terminal to watch an incoming limit buy order match across two resting ask levels.

```sh
python3 -c '
asks = [
    {"id": "s1", "price": 10050, "qty": 3, "seq": 1},
    {"id": "s2", "price": 10050, "qty": 4, "seq": 2},
    {"id": "s3", "price": 10100, "qty": 5, "seq": 3},
]
asks.sort(key=lambda a: (a["price"], a["seq"]))
remaining = 5
limit_price = 10050
trades = []
for ask in asks:
    if remaining == 0 or ask["price"] > limit_price:
        break
    fill = min(remaining, ask["qty"])
    trades.append((ask["id"], ask["price"], fill))
    remaining -= fill
print("trades:", trades, "remaining_qty:", remaining)
'
```

Expect `trades: [('s1', 10050, 3), ('s2', 10050, 2)] remaining_qty: 0`.

- [ ] Run the snippet and verify `s1` fills before `s2` because both share price `10050` and `s1` has the lower `seq`.
- [ ] Increase `remaining` from `5` to `10` and `limit_price` to `10100` to see the order walk the book into `s3` with `remaining_qty: 0`.
