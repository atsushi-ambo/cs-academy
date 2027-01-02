# Terminal Lab: Hunt Down Two Classic Bugs

Open a macOS or Linux terminal. We will create a tiny buggy script in a temporary folder, trace it with `print()`, and fix it.

## 1. Run the buggy version and observe the wrong output

```sh
lab=$(mktemp -d "${TMPDIR:-/tmp}/debug-lab.XXXXXX")
cat <<'EOF' > "$lab/buggy.py"
def sum_inclusive(start, stop):
    total = 0
    for n in range(start, stop):
        total += n
        print("trace:", n, total)
        return total

print("result:", sum_inclusive(1, 4))
EOF
python3 "$lab/buggy.py"
```

Expected buggy output:

```text
trace: 1 1
result: 1
```

Notice two clues immediately: `trace:` only ran **once**, and it stopped at `1` because `return total` is indented inside the loop.

## 2. Fix both bugs (indentation AND off-by-one `range`)

```sh
cat <<'EOF' > "$lab/fixed.py"
def sum_inclusive(start, stop):
    total = 0
    for n in range(start, stop + 1):
        total += n
    return total

print("result:", sum_inclusive(1, 4))
EOF
python3 "$lab/fixed.py"
```

Expected output:

```text
result: 10
```

## 3. Clean up

```sh
rm -rf "$lab"
```

## Checklist

- [ ] You ran `buggy.py` and saw `trace: 1 1` followed by `result: 1`.
- [ ] You explained out loud why both `return` indentation and `range(start, stop)` caused bugs.
- [ ] You ran `fixed.py` and saw `result: 10`.
