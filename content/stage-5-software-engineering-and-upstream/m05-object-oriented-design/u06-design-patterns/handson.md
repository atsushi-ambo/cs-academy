# Hands-on

Save this as `notify.py` in a scratch folder.

```python
import sys


def make_sender(kind):
    if kind == "console":
        return print
    if kind == "quiet":
        return lambda text: None
    raise ValueError("unknown sender")


def deliver_one(text, policy, send):
    if policy(text):
        send(text)


send = make_sender(sys.argv[1])
for line in sys.stdin:
    deliver_one(line.strip(), lambda text: text.startswith("ERR "), send)
```

```sh
printf 'OK db\nERR disk\n' | python3 notify.py console
printf 'OK db\nERR disk\n' | python3 notify.py quiet
```

Expect `ERR disk` from the first run and no output from the second.
Change `"ERR "` to `"OK "`. The console run now prints `OK db`. Restore the rule.

- [ ] The same delivery code can use either sender.
- [ ] Changing a rule changes the message without changing the sender.
