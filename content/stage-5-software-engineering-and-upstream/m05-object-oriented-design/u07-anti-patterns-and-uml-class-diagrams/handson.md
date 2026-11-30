# Hands-on

Save this as `monitor.py` in a scratch folder.

```python
def report(host, ms):
    if ms >= 100:
        print("slow " + host)


report("db", 99)
report("web", 100)
```

Run `python3 monitor.py`. Expect one line, `slow web`.
Draw boxes for Rule and Monitor. Give Monitor an association to one Rule.
Create Rule with a public `label(ms)` and a field for its limit.
Create Monitor with `record(host, ms)`. Ask the rule for a label, then print only slow hosts.
Use the same limit and inputs. Run the new script and check for the same line.
As a fault check, change the rule to use `>`. The line disappears. Restore `>=`.

- [ ] My drawing shows the direction and count of the link.
- [ ] The refactor kept the output.
- [ ] The edge case changed when I broke the comparison.
