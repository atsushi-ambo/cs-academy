# Home terminal lab

Create a tiny Python script in a temporary folder and practice stepping through it with Python's built-in debugger (`pdb`) or VS Code's debugger.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/debug-lab.XXXXXX") || exit 1
  cat <<'EOF' > "$lab/calc.py"
total = 10
total = total + 5
print("Final:", total)
EOF
  python3 "$lab/calc.py"
  python3 -m pdb -c "b 2" -c "c" -c "p total" -c "n" -c "p total" -c "c" "$lab/calc.py"
)
```

- `b 2` sets a breakpoint on line 2.
- `c` continues until line 2 (pausing **before** line 2 runs).
- The first `p total` prints `10`.
- `n` (step over) executes line 2, so the second `p total` prints `15`.

Check that the first `p total` shows `10` and the second shows `15`.
