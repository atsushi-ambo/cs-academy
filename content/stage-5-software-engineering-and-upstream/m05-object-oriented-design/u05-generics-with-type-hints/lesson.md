# Generics with type hints

## Why
One queue can hold host names or job numbers. A generic preserves the type that callers choose.

## Diagram
```text
WorkQueue[int]     add(int) -> deque -> take() -> int or None
WorkQueue[str]     add(str) -> deque -> take() -> str or None
```

Both queues run the same method bodies. Their type arguments tell a checker which item each holds.

## Example
```python
from typing import TypeVar

T = TypeVar("T")

def head(items: list[T]) -> T:
    return items[0]

print(head(["web"]))  # web
print(head([8]))      # 8
```

## Common mistakes
- An annotation does not convert or validate a value at runtime.
- Use None just for the empty case. Zero and empty strings can be real items.
- Avoid replacing a type variable with Any when the result must follow the input type.

## Real-world use
A job runner keeps queues of typed events. A checker helps catch a job number sent to the host queue.

## Summary
Use TypeVar to link types. Use Generic[T] to share that link across methods.
Test the method behavior as well as the hints.
