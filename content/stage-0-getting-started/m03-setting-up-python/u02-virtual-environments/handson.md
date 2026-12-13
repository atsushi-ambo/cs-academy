# Home terminal lab

Create a temporary virtual environment and inspect how activation changes `PATH` and `which python`.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/venv-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  python3 -m venv .venv
  cat .venv/pyvenv.cfg
  . .venv/bin/activate
  echo "VIRTUAL_ENV=$VIRTUAL_ENV"
  which python
  deactivate
)
```

- `.venv/pyvenv.cfg` stores settings like `home` and `include-system-site-packages`.
- Sourcing `.venv/bin/activate` sets `VIRTUAL_ENV` and puts `.venv/bin` first on `PATH`.
- `deactivate` restores your previous `PATH`.

Check that `which python` points inside `.venv/bin/python` while activated.
