from dataclasses import dataclass, field
from enum import Enum


class ServiceStatus(Enum):
    UP = "up"
    DEGRADED = "degraded"
    DOWN = "down"

    def is_healthy(self):
        return self is ServiceStatus.UP


@dataclass
class ServerNode:
    host: str
    port: int = 443
    tags: list = field(default_factory=list)

    def endpoint(self):
        return f"{self.host}:{self.port}"


@dataclass(frozen=True)
class HealthCheck:
    host: str
    status_code: int

    def ok(self):
        return 200 <= self.status_code < 300
