# Anti-patterns and UML class diagrams

## Why
A big object that knows every rule is hard to change. Draw the jobs and their links first.

## Diagram
```text
+-----------------------+
| LatencyRule           |
| -limit_ms: int        |
| +label(ms: int): str  |
+-----------------------+

Monitor ---- 1 LatencyRule
Monitor 0..* ---- 1 Sink
ProbeGroup *---- 0..* Probe
ConsoleSink ----|> Sink
```

The box names a class, then a private field and a public method.
Each monitor links to one rule.
Read the number next to Sink from the monitor's side. Each monitor has one sink.
Read the number next to Monitor from the sink's side. A sink can serve zero or more monitors.
A group owns zero or more probes. The asterisk stands for the filled diamond at the group end.
In composition, a part can belong to at most one whole at a time.
The hollow triangle points from ConsoleSink to its base, Sink.

## Example
```python
class Rule:
    def __init__(self, limit):
        self._limit = limit

    def label(self, ms):
        return "slow" if ms >= self._limit else "ok"

print(Rule(30).label(30))  # slow
```

The rule has one job. The same code works for different limits.

## Common mistakes
- A list on the class is shared. Put independent lists on instances.
- The same magic number in two places may become two different rules.
- A field that points to an object need not own it. Decide who creates and owns the part.

## Real-world use
A monitor can share its sink with other tools. Its groups can each own separate probe records.

## Summary
Draw the classes and links. Move decisions to the objects that own them.
Use tests to keep the old observable behavior while you refactor.
