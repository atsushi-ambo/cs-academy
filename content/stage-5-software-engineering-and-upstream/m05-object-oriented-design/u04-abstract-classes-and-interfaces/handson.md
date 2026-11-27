# Hands-on: ABC versus Protocol

Save this example as `experiment.py` in a scratch directory outside the course repository.
Run `python3 experiment.py` from that directory.

```python
from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


class Storage(ABC):
    @abstractmethod
    def save(self, key, value):
        pass


@runtime_checkable
class Saver(Protocol):
    def save(self, key, value): ...


class Memory:
    def __init__(self):
        self.data = {}

    def save(self, key, value):
        self.data[key] = value


try:
    Storage()
except TypeError:
    print("abstract: cannot create")
print(isinstance(Memory(), Storage), isinstance(Memory(), Saver))
```

Expected output

```text
abstract: cannot create
False True
```

Now make `Memory` inherit from `Storage` and run the file again. Predict the last line before you run it.
Then rename `save` in `Memory` to `store`. What happens to the last line? What happens when you create `Memory()`?
