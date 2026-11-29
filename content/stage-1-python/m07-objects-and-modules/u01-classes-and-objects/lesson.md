# Classes and objects

## Why use objects?

Two shelves need the same actions, such as adding stock. Each shelf needs its own data.

## One method, two objects

```text
left.add(2)  -> same method with self = left  -> left.count
right.add(2) -> same method with self = right -> right.count
```

Text description. Both calls run the same method body. The left call uses left as self. The right call uses right as self.

## Example

```python
class Shelf:
    def __init__(self, count):
        self.count = count

    def add(self, amount):
        self.count += amount

    def __repr__(self):
        return "Shelf(" + str(self.count) + ")"

left = Shelf(1)
right = Shelf(1)
left.add(2)
print(left, right)
```

Expected output

```text
Shelf(3) Shelf(1)
```

## Common mistakes

Assigning to `count` inside a method does not set `self.count`.
A list set in the class body is shared. Set `self.items = []` in `__init__` to keep each list separate.

## At work

Use an object to store a service's settings or keep a set of counts together.
Give `__repr__` enough information to see its state during debugging.

## Summary

A class defines methods. An instance holds its own data when you set it on self.
