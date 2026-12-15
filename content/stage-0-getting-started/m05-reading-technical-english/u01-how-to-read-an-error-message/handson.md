# Home terminal lab

Trigger two common Python errors in a temporary script and practice reading the bottom line and line number first.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/err-lab.XXXXXX") || exit 1
  cat <<'EOF' > "$lab/buggy.py"
def load_port(cfg):
    return int(cfg["port"])

print(load_port({"host": "localhost"}))
EOF
  python3 "$lab/buggy.py"
  echo "Exit code: $?"
)
```

- Start at the **last line**: `KeyError: 'port'`.
- Look just above it for the **file and line number**: `buggy.py`, line 2, in `load_port`.
- Notice the non-zero exit code (`1`).

Check that you can identify the error type (`KeyError`), missing key (`'port'`), and line number (`2`).
