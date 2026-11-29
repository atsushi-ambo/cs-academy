# Abstract classes and interfaces (ABC and Protocol)

## Why

Your tool should save results without caring where. If every piece of code asks "is this a file or memory?", each new backend breaks old code.
An interface is a small promise: these methods exist. Code that depends on the promise works with any implementation.

## Diagram

```text
 caller --uses--> [ Storage interface: save / load / delete / keys ]
                         ^                   ^                    ^
                 MemoryStorage         FileStorage          CachedStorage(wrapper)
```

The caller knows only the box at the top. The three classes below can be swapped without changing the caller.

## Example

```python
from abc import ABC, abstractmethod
from typing import Protocol

class Storage(ABC):
    @abstractmethod
    def save(self, key, value): pass
    @abstractmethod
    def load(self, key): pass

class Saver(Protocol):
    def save(self, key, value): ...
```

`Storage()` raises TypeError. A subclass must fill in `save` and `load` before it can be created.
A class with a compatible `save` signature matches `Saver` in static type checking without inheriting from it.

## Common mistakes

- Raising `NotImplementedError` in a normal base class. The error appears late, only when someone calls the method.
- Writing a base method that reaches into a subclass attribute such as `self.data`.
- Forgetting `@runtime_checkable` and then calling `isinstance` on a Protocol. It also checks only method names, not arguments.
- Build file paths from validated keys in a private app directory that contains no symlinks and has no untrusted writers.

## At work

Storage, notifier, and clock interfaces let you test with a fake and deploy with the real thing.
A wrapper such as a cache can wrap any backend because it needs only the interface.

## Summary

Use an ABC when you own the family and want shared code and early errors. Use a Protocol when any class with the right methods should be accepted.
Either way, depend on the interface, not on one class.

## Model explanation

A normal ABC subclass must supply the abstract methods before Python can create an instance. For a Protocol, a static checker looks for methods with compatible signatures. If my code uses only the Storage interface, I can swap a memory version for a file version without changing it.
