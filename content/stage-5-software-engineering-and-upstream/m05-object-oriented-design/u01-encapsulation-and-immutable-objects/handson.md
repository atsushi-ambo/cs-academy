# Hands-on: freeze an endpoint

Save this example as `experiment.py` in a scratch directory outside the course repository.
Run `python3 experiment.py` from that directory.

```python
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int


web = Endpoint("web01", 80)
try:
    web.port = 8080
except AttributeError:
    print("blocked")
moved = replace(web, port=8080)
print(web)
print(moved)
print(len({web, Endpoint("web01", 80)}))
```

Expected output

```text
blocked
Endpoint(host='web01', port=80)
Endpoint(host='web01', port=8080)
1
```

Now break it on purpose. Remove `frozen=True` and run the file again.
Predict three changes before you run it: the first line, the last line, and whether any error appears.
Put `frozen=True` back when you are done.
