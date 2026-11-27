# Encapsulation and immutable objects

## Why

A server object must never hold the port -5. If any code can assign any value, one careless line breaks every user of the object.
Encapsulation keeps the data and its rules in one class. Immutability goes further: an object that cannot change cannot be broken later.

## Diagram

```text
caller ---> [ method / property setter ] ---> _port (inside the object)
              checks the rule first            stored only if the rule holds
caller -X-> _port                              (possible in Python, but a bad habit)
```

The caller talks to a guard. The guard checks the rule, then stores the value. The `_` name marks the stored value as internal.

## Example

```python
class Server:
    def __init__(self, port):
        self.port = port            # runs the setter below

    @property
    def port(self):
        return self._port

    @port.setter
    def port(self, value):
        if not 1 <= value <= 65535:
            raise ValueError("bad port")
        self._port = value
```

`Server(0)` raises ValueError. `web.port = 8080` works. A frozen dataclass is the shortest immutable value object:
`@dataclass(frozen=True)` blocks assignment and adds a hash, so equal values collapse in a set.

## Common mistakes

- Thinking `_name` blocks access. It does not. It is a signal to other programmers.
- Validating in `__init__` but not in the setter, so later assignments skip the rule.
- Returning an internal list from a getter. Return a copy or a tuple.
- Thinking `frozen=True` freezes what the fields hold. A list inside a frozen object can still change. Use a tuple.

## At work

Config objects, endpoints, and alert thresholds are good value objects: build once, share freely, use as dict keys.
Mutable objects such as a connection pool or a job queue are where you need guards and defensive copies.

## Summary

State the invariant, protect it in one place, and never give out a handle to private data.
When an object does not need to change, make it immutable. It is then safe to share and safe to hash.

## Model explanation

If every caller checks the port, one caller can forget, and the object can hold a bad value. A property setter checks the rule in one place. A frozen Endpoint cannot change after creation, so two services can share it. It is also hashable, so it works as a dict key.
