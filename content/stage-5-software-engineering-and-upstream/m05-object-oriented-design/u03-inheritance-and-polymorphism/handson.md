# Hands-on: dispatch and super

Save this example as `experiment.py` in a scratch directory outside the course repository.
Run `python3 experiment.py` from that directory.

```python
class Notifier:
    def send(self, text):
        return "log: " + text


class Email(Notifier):
    def send(self, text):
        return "email: " + super().send(text)


class Pager(Notifier):
    def send(self, text):
        return "page: " + text


for channel in [Notifier(), Email(), Pager()]:
    print(channel.send("disk full"))
```

Expected output

```text
log: disk full
email: log: disk full
page: disk full
```

Now add a `Slack` subclass whose `send` returns `"slack: " + text`. Add `Slack()` to the list.
Check that you did not need to change the loop. That is polymorphism at work.
Then make `Pager.send` raise `PermissionError` and notice which lines of the loop stop working.
