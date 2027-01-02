# Terminal Lab: Race Linear Scan vs Halving Search

Run this small experiment in your macOS or Linux terminal using `python3`. It prints how many halving steps it takes to shrink several page counts down to `1`, and compares that against scanning every page one by one.

## Step 1: Run the comparison

```sh
python3 - <<'EOF'
def halving_steps(pages):
    steps = 0
    while pages > 1:
        pages = pages // 2
        steps = steps + 1
    return steps

for size in [1, 16, 1024, 1_000_000]:
    print(f"pages={size:>9}  linear={size:>9}  halving={halving_steps(size)}")
EOF
```

Expected output:

```text
pages=        1  linear=        1  halving=0
pages=       16  linear=       16  halving=4
pages=     1024  linear=     1024  halving=10
pages=  1000000  linear=  1000000  halving=19
```

Notice the jump from `1024` to `1_000_000`: almost 1,000 times more pages, yet only **9 more halving steps**!

## Step 2: Test the three functions interactively

```sh
python3 - <<'EOF'
def ticket_price(age):
    if age < 6:
        return 0
    elif age < 18:
        return 800
    elif age >= 65:
        return 1000
    return 1500

def count_countdown(start):
    items = []
    while start > 0:
        items.append(start)
        start = start - 1
    return items

for age in [5, 6, 17, 18, 64, 65]:
    print(f"age={age:>2} -> {ticket_price(age)}")
print("countdown(5):", count_countdown(5))
print("countdown(0):", count_countdown(0))
EOF
```

## Step 3: Break and observe

1. In Step 1, change `while pages > 1:` to `while pages >= 1:` and rerun. Observe how every count shifts up by `1` (even `pages=1` prints `1` instead of `0`).
2. In Step 2, swap the `if age < 6:` and `elif age < 18:` lines and rerun. Notice what `age=5` prints!

## Checklist

- [ ] You saw `10` steps for `1024` pages and `19` steps for `1000000` pages.
- [ ] You observed the off-by-one bug caused by `>= 1`.
- [ ] You observed why `age < 6` must be checked before `age < 18`.
- [ ] You can explain Input -> Algorithm -> Output for one function above.
