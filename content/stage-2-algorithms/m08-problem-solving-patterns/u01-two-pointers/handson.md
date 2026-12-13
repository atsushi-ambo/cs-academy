# Hands-on: Two pointers step counter

Save this script as `two_pointers_bench.py` in a scratch directory and run `python3 two_pointers_bench.py`.

```python
nums = list(range(1, 201))
target = 250
left, right = 0, len(nums) - 1
steps = 0
while left < right:
    steps += 1
    total = nums[left] + nums[right]
    if total == target:
        print("pair:", (left, right), "values:", (nums[left], nums[right]), "steps:", steps)
        break
    if total < target:
        left += 1
    else:
        right -= 1
```

Expected output:

```text
pair: (49, 199) values: (50, 200) steps: 50
```

Change `target` to `399` and predict how many steps the loop takes before running again.
