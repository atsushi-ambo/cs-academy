# Hands-on

Save this example as `racks.py` in a scratch directory. Run `python3 racks.py`.

```python
class Rack:
    def __init__(self):
        self.items = []

    def put(self, name):
        self.items.append(name)

left = Rack()
right = Rack()
left.put("cable")
print(left.items, right.items)
```

Expected output

```text
['cable'] []
```

Replace the whole initializer with `items = []` at the same indent as `def put`.
Run again. This time both lists show `['cable']`. Restore the initializer to separate the racks.

- [ ] I made two objects with independent data.
- [ ] I observed a change to shared data and then repaired it.
- [ ] If I keep the script in my practice repo, I can commit it as a record of the experiment.
