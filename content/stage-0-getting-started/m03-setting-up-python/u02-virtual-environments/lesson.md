# Virtual environments: why and how

## Why
Project A might need `requests 2.28`, while Project B needs `requests 2.32`. A **virtual environment** (`.venv`) gives each project its own `site-packages` folder so they never collide.

## Map
```text
project-a/.venv/bin/python -> uses project-a/.venv/lib/.../site-packages
project-b/.venv/bin/python -> uses project-b/.venv/lib/.../site-packages
```

## Example
```sh
uv venv .venv
source .venv/bin/activate
which python
deactivate
```
Activating `.venv` prepends `.venv/bin` to `PATH` and sets `VIRTUAL_ENV`. `uv run` automatically uses `.venv` without manual activation.

## Common mistake
Committing the `.venv/` folder to Git. Always add `.venv/` to `.gitignore` and commit only `pyproject.toml` and `uv.lock`.

## At work
When `ModuleNotFoundError` happens even after you installed a package, check `which python` — you probably installed it into one environment and ran another.

## Summary
A virtual environment isolates each project's dependencies by pointing `PATH` and `site-packages` at a local `.venv` folder.
