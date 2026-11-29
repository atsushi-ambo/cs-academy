# Writing tests with unittest and pytest

## Why

Test one small rule before it becomes part of a bigger program.
A test should pass on correct code and detect at least one way the rule could be broken.

## Follow one test

```text
Arrange inputs and expected value -> Act by calling the code -> Assert with the result
```

First choose the expected answer from the rule. Then call the function and compare the results.

## Example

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

This prints `True`. The test expects three free slots after one is used.

## Common mistakes

Comparing a value to itself cannot show a bad result.
Keep the call that should raise inside the `with self.assertRaises(...):` block.
For a rule that changes at some count, check both sides of that count.

## At work

Test a server's job limit with counts below, at, and above the limit.
Use `subTest` to see which case fails in a loop.

## Summary

Arrange, act, assert. Use `assertEqual` for results and `assertRaises` for errors.
A test can also check that the function leaves its inputs alone.

## Model answer

I test the last count at the low fee and the first count at the high fee. Both checks pass when the function follows the rule. A function that changes the price too early fails at the lower count.
