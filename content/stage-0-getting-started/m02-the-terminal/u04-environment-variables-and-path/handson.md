# Home terminal lab

Inspect `PATH` and test how `export` passes an environment variable to a child Python process.

```sh
(
  export LAB_MODE=practice
  echo "Shell sees: $LAB_MODE"
  python3 -c 'import os; print("Python sees:", os.environ.get("LAB_MODE"))'
  which python3
)
```

- `export LAB_MODE=practice` makes `LAB_MODE` visible to child processes started inside the parentheses.
- `os.environ.get("LAB_MODE")` reads the variable inside Python.
- `which python3` prints the exact path the shell found in `PATH`.

Check that both the shell and Python print `practice`, and `which python3` prints a path starting with `/`.
