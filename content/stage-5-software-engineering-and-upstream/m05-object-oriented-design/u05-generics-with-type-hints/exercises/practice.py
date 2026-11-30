from collections import deque
from typing import Generic, Optional, TypeVar

T = TypeVar("T")


def last_or(items, fallback):
    raise NotImplementedError


class Slot(Generic[T]):
    def __init__(self, value: T):
        raise NotImplementedError


class WorkQueue(Generic[T]):
    def __init__(self):
        raise NotImplementedError
