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

class Storage(ABC):                 # abstract class: needs inheritance
    @abstractmethod
    def save(self, key, value): pass
    @abstractmethod
    def load(self, key): pass

class Saver(Protocol):              # protocol: needs only matching methods
    def save(self, key, value): ...
```

`Storage()` raises TypeError. A subclass must fill in `save` and `load` before it can be created.
A class with a `save` method matches `Saver` without inheriting from it.

## Common mistakes

- Raising `NotImplementedError` in a normal base class. The error appears late, only when someone calls the method.
- Writing a base method that reaches into a subclass attribute such as `self.data`.
- Forgetting `@runtime_checkable` and then calling `isinstance` on a Protocol. It also checks only method names, not arguments.
- Putting an unchecked key into a file path. `../secret` leaves the directory. Allow a small set of characters.

## At work

Storage, notifier, and clock interfaces let you test with a fake and deploy with the real thing.
A wrapper such as a cache can wrap any backend because it needs only the interface.

## Summary

Use an ABC when you own the family and want shared code and early errors. Use a Protocol when any class with the right methods should be accepted.
Either way, depend on the interface, not on one class.

## Model explanation

An abstract base class needs subclasses to inherit from it, and Python refuses to create the object until every abstract method is filled in. A Protocol only describes the methods, so any class with them matches. If my code uses only the Storage interface, I can swap a memory version for a file version without changing it.
