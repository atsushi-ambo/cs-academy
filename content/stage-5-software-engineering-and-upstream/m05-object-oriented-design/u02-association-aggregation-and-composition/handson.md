# Hands-on: share one notifier

Save this example as `experiment.py` in a scratch directory outside the course repository.
Run `python3 experiment.py` from that directory.

```python
class Notifier:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)


class Service:
    def __init__(self, name, notifier):
        self.name = name
        self._notifier = notifier

    def fail(self):
        self._notifier.send(self.name + " is down")


shared = Notifier()
api = Service("api", shared)
db = Service("db", shared)
api.fail()
db.fail()
print(shared.sent)
```

Expected output

```text
['api is down', 'db is down']
```

Now change `Service` so it creates its own notifier: `self._notifier = Notifier()` and no parameter.
Predict what `shared.sent` holds before you run it again.
Which relation was it before, and which is it now?
