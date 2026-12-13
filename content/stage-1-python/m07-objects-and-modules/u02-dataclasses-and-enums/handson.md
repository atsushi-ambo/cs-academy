# Hands-on: Typed Server Inventory

Time: about 20 minutes. Type every command yourself to build muscle memory.

## Goal

Model a small fleet of servers using `@dataclass` and `Enum`, and print a
status summary.

## Step 1. Create a project folder with Git

```bash
mkdir -p ~/cs-academy-work/s1-dataclasses
cd ~/cs-academy-work/s1-dataclasses
git init
```

## Step 2. Write `inventory.py`

```python
from dataclasses import dataclass, field
from enum import Enum


class ServiceStatus(Enum):
    UP = "up"
    DEGRADED = "degraded"
    DOWN = "down"


@dataclass
class ServerNode:
    host: str
    status: ServiceStatus
    port: int = 443
    tags: list[str] = field(default_factory=list)


fleet = [
    ServerNode("web01", ServiceStatus.UP, tags=["edge"]),
    ServerNode("db01", ServiceStatus.DEGRADED, port=5432, tags=["primary"]),
]

for node in fleet:
    print(f"{node.host}:{node.port} [{node.status.name}] tags={node.tags}")
```

Run it:

```bash
python3 inventory.py
```

Expected output:

```text
web01:443 [UP] tags=['edge']
db01:5432 [DEGRADED] tags=['primary']
```

## Step 3. Commit your work

```bash
git add inventory.py
git commit -m "Add typed server inventory with dataclass and Enum"
```

## Done when

- [ ] `python3 inventory.py` prints both server lines cleanly.
- [ ] You verified that `ServiceStatus("bad")` raises `ValueError` in the REPL.
- [ ] The work is committed with Git.
