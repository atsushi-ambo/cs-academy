# Hands-on

Save this example as `experiment.py` in a scratch folder.
Run `python3 experiment.py` from that folder.

```python
import unittest

def free_slots(used):
    return 4 - used

class Checks(unittest.TestCase):
    def test_one_used(self):
        self.assertEqual(free_slots(1), 3)

result = unittest.TestResult()
Checks("test_one_used").run(result)
print(result.wasSuccessful())
```

Expected output

```text
True
```

Change return 4 - used to return 4. Keep the test the same and run again.

Expected output after the change

```text
False
```

Check that you can predict both outputs and explain what changed.
If the scratch folder is a Git repository, commit your experiment there as a record.
