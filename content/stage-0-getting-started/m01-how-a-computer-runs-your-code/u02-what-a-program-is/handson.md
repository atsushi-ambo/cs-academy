# Home terminal lab

Use a macOS or Linux terminal to run a tiny Python program and inspect its process ID and exit code.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/prog-lab.XXXXXX") || exit 1
  cat <<'EOF' > "$lab/show_pid.py"
import os
print("PID:", os.getpid())
EOF
  python3 "$lab/show_pid.py"
  echo "Exit code: $?"
  python3 "$lab/show_pid.py"
)
```

- `os.getpid()` prints the **PID** of the running Python process.
- `$?` prints the **exit code** of the last command (`0` means success).
- Running the same file twice starts two separate processes, so the two PIDs are different.

Check that you see two different PID numbers and `Exit code: 0`.
