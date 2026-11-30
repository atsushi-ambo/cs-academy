# Hands-on

Save this as `hint_demo.py` in a scratch folder.

```python
from typing import TypeVar

T = TypeVar("T")

def head(items: list[T]) -> T:
    return items[0]

host: str = head([7])
print(host)
```

```sh
python3 hint_demo.py
```

Expect `7`. Python does not enforce the annotation.
If you have mypy installed at home, run `python3 -m mypy hint_demo.py`.
Expect a type error about the integer where a string is expected. The exact wording may differ.
Change `head([7])` to `head(["edge"])`. Expect `edge` from Python and no type errors from mypy.

- [ ] I saw Python run the first version.
- [ ] I ran a static checker if available and compared both versions.
