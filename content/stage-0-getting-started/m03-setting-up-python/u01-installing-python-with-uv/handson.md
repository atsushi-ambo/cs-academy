# Home terminal lab

Check your `uv` installation and verify which Python version `uv run` uses in a temporary project folder.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/uv-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  uv --version
  uv python pin 3.13
  cat .python-version
  uv run python --version
)
```

- `uv --version` confirms `uv` is on your `PATH`.
- `uv python pin 3.13` creates a `.python-version` file containing `3.13`.
- `uv run python --version` runs Python 3.13 without changing your system Python.

Check that `.python-version` contains `3.13` and `uv run python --version` prints `Python 3.13.x`.
