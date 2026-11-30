# Hands-on

In a scratch folder, save this as `test_snapshot.py`.

```python
import json
import unittest
from os.path import join
from tempfile import TemporaryDirectory


def write_snapshot(path):
    with open(path, "w", encoding="utf-8") as stream:
        json.dump({"failed": 2}, stream)


class SnapshotTest(unittest.TestCase):
    def test_wire_shape(self):
        with TemporaryDirectory() as folder:
            path = join(folder, "report.json")
            write_snapshot(path)
            with open(path, encoding="utf-8") as stream:
                self.assertEqual(json.load(stream), {"failed": 2})
```

```sh
python3 -m unittest -v test_snapshot
```

Expect one test and `OK`. Change the writer's key to `"failures"`.
Run the command again. Expect `FAILED (failures=1)`. Restore the key.

- [ ] The test reads the real file and checks its data.
- [ ] Changing the writer alone makes the test fail.
- [ ] The passing run leaves no report in the scratch folder.
