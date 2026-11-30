from collections import deque
from typing import Generic, Optional, TypeVar

T = TypeVar("T")


def last_or(items: list[T], fallback: T) -> T:
    if items:
        return items[-1]
    return fallback


class Slot(Generic[T]):
    def __init__(self, value: T):
        self._value = value

    def get(self) -> T:
        return self._value

    def replace(self, value: T) -> None:
        self._value = value


class WorkQueue(Generic[T]):
    def __init__(self):
        self._pending: deque[T] = deque()

    def add(self, item: T) -> None:
        self._pending.append(item)

    def take(self) -> Optional[T]:
        if self._pending:
            return self._pending.popleft()
        return None
