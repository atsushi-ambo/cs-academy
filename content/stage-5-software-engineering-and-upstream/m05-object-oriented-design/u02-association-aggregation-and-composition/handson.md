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

Change the constructor to `def __init__(self, name):` and set `self._notifier = Notifier()`.
Change the calls to `Service("api")` and `Service("db")`. Keep `shared = Notifier()` and the print.
Predict its output, then run the script. It prints `[]` because each service sends to its own notifier.
Which relation was it before, and which is it now?
