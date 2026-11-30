# Design patterns

## Why
A new destination, a changed log interface, and a new alert rule should cause different changes.

## Diagram
```text
factory -> sink
             ^
deliver -----+ (send)
   |
   +-> policy (accept or reject)

LogAdapter.send -> LegacyLog.write
```

A factory makes the sink. Deliver asks the policy and sends accepted text.
An adapter can be the sink and pass that text to an old log.

## Example
```python
def deliver_one(text, policy, send):
    if policy(text):
        send(text)

deliver_one("ERR disk", lambda text: text.startswith("ERR "), print)  # ERR disk
```

The policy and destination arrive as function values.

## Common mistakes
- A factory should make an object. Avoid mixing rule checks into creation.
- An adapter should translate the interface. Preserve the original content.
- A strategy can be a function. Use a class if it needs its own state or several methods.

## Real-world use
An alert tool can keep the same delivery loop when the on-call team changes its filter or log.

## Summary
Use a factory for creation, an adapter for a mismatch in interfaces, and a strategy for a choice of rule.
