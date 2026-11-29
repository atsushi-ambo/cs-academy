# Inheritance and polymorphism

## Why

Many objects share most of their behavior: every alert has a text and a label, but a page alert also wakes a person.
Inheritance lets a child reuse its parent. Polymorphism lets you treat all of them through one call, so the code that sends alerts does not grow a new `if` for every kind.

## Diagram

```text
         Notifier.send()
          /          \
  Email.send()    Pager.send()      <- each overrides send

channels = [Notifier(), Email(), Pager()]
for channel in channels:  channel.send("down")   # Python picks the right send
```

The arrows point from child to parent. The loop sees only `send`. The real class of each object chooses the code that runs.

## Example

```python
class Alert:
    def __init__(self, text):
        self.text = text

    def label(self):
        return "ALERT " + self.text


class PageAlert(Alert):
    def __init__(self, text, oncall):
        super().__init__(text)
        self.oncall = oncall

    def label(self):
        return super().label() + " -> " + self.oncall
```

`super()` searches the next classes in the method resolution order. Here it reaches the parent. When overriding `__init__`, call `super().__init__(...)` if the subclass needs the parent setup.

## Common mistakes

- Calling `self.label()` inside `label` when you meant `super().label()`. That recurses forever.
- Forgetting `super().__init__(...)`, so the parent's attributes are missing.
- Using `type(x) is Alert`, which rejects subclasses. Use `isinstance`.
- Breaking the contract: a mutable `Square(Rectangle)`, or a `ReadOnlyFile` whose `write` raises.
  The Liskov rule is: code that works with the parent must work with every child.

## At work

Notifier channels, deploy targets, and health checks often form small hierarchies. A new channel should need no change in the code that loops over channels.
When a child must remove a feature, split the parent instead: `ReadableFile` has `read`, and `WritableFile` adds `write`.

## Summary

Use inheritance for a true is-a that keeps the parent's promises. Override only what changes and call `super()` for the rest.
Let polymorphism replace type checks. If a child cannot keep the contract, change the design.

## Model explanation

A subclass is substitutable if any code that works with the parent also works with the child. A mutable Square breaks this, because code that sets the width expects the height to stay the same. A better design puts only the shared promises in the parent and adds extra abilities in a child.
