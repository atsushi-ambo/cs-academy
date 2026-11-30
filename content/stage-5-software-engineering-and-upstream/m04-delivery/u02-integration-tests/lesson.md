# Integration tests

## Why
The summary and file reader may each work alone. The stored field names must agree.

## Diagram
```text
checks -> summary dict -> JSON file -> loaded dict
                            |
                            +-> separate file assertion
```

The service writes a dictionary to a file and then reads it back. A test also inspects the file itself.

## Example
```python
import json

wire = json.dumps({"failed": 2})
print(json.loads(wire)["failed"])  # 2
```

In a file test, put the file in a fresh `TemporaryDirectory`.
A direct reader can check the JSON schema even when two components share a bug.

## Common mistakes
- Checking only that a file exists misses wrong values.
- Sharing a path across tests can make them rely on execution order.
- A fake store can test a caller. Use a real store when testing its file format.

## Real-world use
A worker writes a snapshot that a monitoring tool reads later. A wrong key can hide failed checks.

## Summary
Test functions alone, then join real components at the boundary you want to check.
Give each test an isolated fixture.
