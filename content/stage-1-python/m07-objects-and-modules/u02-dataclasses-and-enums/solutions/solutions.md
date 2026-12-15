# Solutions and Explanations

## 1. `ServiceStatus`

```python
class ServiceStatus(Enum):
    UP = "up"
    DEGRADED = "degraded"
    DOWN = "down"

    def is_healthy(self):
        return self is ServiceStatus.UP
```

- Subclassing `Enum` ensures only the three declared states exist.
- `self is ServiceStatus.UP` checks identity against the singleton enum member.

## 2. `ServerNode`

```python
@dataclass
class ServerNode:
    host: str
    port: int = 443
    tags: list = field(default_factory=list)

    def endpoint(self):
        return f"{self.host}:{self.port}"
```

- `field(default_factory=list)` gives each `ServerNode` instance its own list.
- `@dataclass` generates `__init__`, `__repr__`, and `__eq__` automatically.

## 3. `HealthCheck`

```python
@dataclass(frozen=True)
class HealthCheck:
    host: str
    status_code: int

    def ok(self):
        return 200 <= self.status_code < 300
```

- `frozen=True` prevents mutation after creation and makes `HealthCheck`
  hashable (usable in sets and as dict keys).
