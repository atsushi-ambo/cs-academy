# Hands-on: Test retry budgets and `while` loop exits

Run these commands with `python3 -c` in your terminal to trace top-tested `while` conditions, `break`, and `continue`.

## 1. Trace the test-work-update cycle

Watch each condition test and budget update step by step:

```sh
python3 -c '
budget = 2
round_num = 0
while budget > 0:
    round_num += 1
    print(f"round {round_num}: check server (budget before update={budget})")
    budget -= 1
print("done, budget =", budget)
'
```

Expected output:

```text
round 1: check server (budget before update=2)
round 2: check server (budget before update=1)
done, budget = 0
```

## 2. Exit early with `break` vs skip with `continue`

Trace `break` stopping the loop while budget remains, and `continue` skipping the rest of one iteration:

```sh
python3 -c '
left = 3
while left > 0:
    left -= 1
    if left == 1:
        print("ready early! breaking at left =", left)
        break
    print("checked, left =", left)
print("after break, left =", left)

print("--- continue example ---")
n = 0
while n < 4:
    n += 1          # update BEFORE continue!
    if n == 2:
        continue
    print("processed n =", n)
'
```

Expected output:

```text
checked, left = 2
ready early! breaking at left = 1
after break, left = 1
--- continue example ---
processed n = 1
processed n = 3
processed n = 4
```

## 3. Edge-case experiments

Verify what happens when the initial budget is `0` (zero checks), and compare `left -= 1` before vs after `if` on a boundary:

```sh
python3 -c '
budget = 0
runs = 0
while budget > 0:
    runs += 1
    budget -= 1
print("zero-budget runs:", runs)
'
```

Expected output:

```text
zero-budget runs: 0
```

If `n += 1` had been placed *after* `continue` in the earlier example, `n` would stay `2` forever and create an infinite loop.

## セルフチェック（日本語）

- [ ] `while` はループ本体の実行前に条件を判定するため、`budget = 0` なら1回も実行されないことを確認した。
- [ ] `break` を使うと、条件がまだ真（`left == 1`）でも即座にループを抜けることを確かめた。
- [ ] `continue` を使うとき、状態更新（`n += 1`）を `continue` より前に書かないと無限ループになる理由を説明できる。
