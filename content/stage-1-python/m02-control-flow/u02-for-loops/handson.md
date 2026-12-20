# Hands-on: Trace `for` loops and `range` boundaries

Run these snippets with `python3 -c` in your terminal (or inside `python3` REPL) to observe `for`, `range()`, `enumerate()`, and running totals.

## 1. Iterate over values vs indexes

Compare looping directly over items with looping over indexes:

```sh
python3 -c '
hosts = ["web", "db", "cache"]
for host in hosts:
    print("value:", host)
for i in range(len(hosts)):
    print("index:", i, "->", hosts[i])
'
```

Expected output:

```text
value: web
value: db
value: cache
index: 0 -> web
index: 1 -> db
index: 2 -> cache
```

## 2. Inspect `range(start, stop, step)` and accumulators

Test positive steps, negative countdowns, and a running total:

```sh
python3 -c '
print("step +2:", list(range(2, 6, 2)))
print("countdown:", list(range(3, -1, -1)))

prices = [120, 80, 50]
total = 0
for price in prices:
    total += price
    print("added", price, "-> total:", total)
'
```

Expected output:

```text
step +2: [2, 4]
countdown: [3, 2, 1, 0]
added 120 -> total: 120
added 80 -> total: 200
added 50 -> total: 250
```

## 3. Edge-case experiments

See what happens when `stop` equals `start`, when the step goes the wrong way, or when the input list is empty:

```sh
python3 -c '
print("empty range(5, 5):", list(range(5, 5)))
print("wrong direction :", list(range(3, 0)))
print("stop at 0       :", list(range(3, 0, -1)))

empty_prices = []
total = 0
for p in empty_prices:
    total += p
print("empty total:", total)
'
```

Expected output:

```text
empty range(5, 5): []
wrong direction : []
stop at 0       : [3, 2, 1]
empty total: 0
```

Notice `stop` is always exclusive: `range(2, 6, 2)` stops before `6`, and `range(3, 0, -1)` stops before `0` (so you need `-1` to include `0`).

## セルフチェック（日本語）

- [ ] `range(start, stop, step)` で `stop` 自身が結果に含まれないことを確認した。
- [ ] `range(3, 0)` が空になり、カウントダウンには負の `step`（`-1`）が必要だと説明できる。
- [ ] 合計を求める変数 `total = 0` をループの外で初期化する理由を説明できる。
- [ ] 空リストを渡してもエラーにならず `total` が `0` のままになることを確かめた。
