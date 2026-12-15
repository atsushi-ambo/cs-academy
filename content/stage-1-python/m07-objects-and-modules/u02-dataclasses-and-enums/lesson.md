# Dataclasses and enums

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## `@dataclass`

The `@dataclass` decorator automatically generates `__init__`, `__repr__`, and
`__eq__` from type-annotated class attributes:

```python
from dataclasses import dataclass, field

@dataclass
class ServerNode:
    host: str
    port: int = 443
    tags: list[str] = field(default_factory=list)

    def endpoint(self):
        return f"{self.host}:{self.port}"
```

- Use `field(default_factory=list)` (or `dict`, `set`) for mutable defaults so
  every instance gets its own fresh container.
- Pass `frozen=True` to make instances immutable (and usable as dict keys or in
  sets when all fields are hashable).

## `Enum`

An `Enum` defines a fixed set of named values, preventing typos and magic
strings:

```python
from enum import Enum

class ServiceStatus(Enum):
    UP = "up"
    DEGRADED = "degraded"
    DOWN = "down"

    def is_healthy(self):
        return self is ServiceStatus.UP
```

- Access member name with `.name` (`"UP"`) and underlying value with `.value`
  (`"up"`).
- Convert a value to a member with `ServiceStatus("up")` (invalid values raise
  `ValueError`).
- Compare Enum members with `is` (e.g., `status is ServiceStatus.UP`), not to
  raw strings.

## Summary

- Use `@dataclass` for structured records instead of raw dicts or boilerplate
  classes.
- Use `field(default_factory=...)` for mutable fields and `frozen=True` for
  immutable value objects.
- Use `Enum` for finite sets of states so invalid values fail fast.
