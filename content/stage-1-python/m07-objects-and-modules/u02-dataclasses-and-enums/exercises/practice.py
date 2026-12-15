"""Exercises for "Dataclasses and enums".

Replace each stub with your solution.
"""

from dataclasses import dataclass, field
from enum import Enum


class ServiceStatus(Enum):
    """Enum with UP='up', DEGRADED='degraded', DOWN='down' and is_healthy(self).

    `is_healthy()` returns True only for ServiceStatus.UP.
    """

    pass


@dataclass
class ServerNode:
    """Dataclass with host: str, port: int = 443, tags: list = field(default_factory=list).

    Add method `endpoint(self)` returning f"{self.host}:{self.port}".
    """

    host: str = ""

    def endpoint(self):
        raise NotImplementedError


@dataclass(frozen=True)
class HealthCheck:
    """Frozen dataclass with host: str and status_code: int.

    Add method `ok(self)` returning True when 200 <= self.status_code < 300.
    """

    host: str = ""
    status_code: int = 0

    def ok(self):
        raise NotImplementedError
