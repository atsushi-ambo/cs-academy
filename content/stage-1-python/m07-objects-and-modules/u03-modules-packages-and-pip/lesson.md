# Modules, packages, and pip

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## Modules and imports

Every `.py` file is a **module**. Import forms:

```python
import json                        # json.loads(...)
from pathlib import Path           # Path(...)
import urllib.parse as urlparse    # urlparse.urlparse(...)
```

Never name your own `.py` file after a standard library module (like `json.py`
or `logging.py`), or it will **shadow** the stdlib module!

## The `if __name__ == "__main__":` guard

When Python imports a module, it runs all top-level code in that file.
`__name__` is `"__main__"` **only** when the file is executed directly:

```python
def greet(name):
    return f"hello, {name}"

if __name__ == "__main__":
    print(greet("ops"))
```

## Packages and `sys.path`

A **package** is a folder of modules (typically containing `__init__.py`).
Dotted names map directly to paths:

- `netops` (package) -> `netops/__init__.py`
- `netops.checks` (module) -> `netops/checks.py`

Python locates imports by searching `sys.path` in order and caching loaded
modules in `sys.modules`.

## Third-party packages with `pip` and `uv`

Install external packages inside a virtual environment and **pin** versions so
every teammate and CI runner gets the exact same code:

```text
# requirements.txt
httpx==0.28.1
pytest==8.3.4
```

```bash
pip install -r requirements.txt
# or with uv:
uv add httpx
```

## Summary

- Split code into modules and packages with clean, explicit imports.
- Guard runnable script code with `if __name__ == "__main__":`.
- Keep third-party dependencies inside virtual environments and pin versions.
