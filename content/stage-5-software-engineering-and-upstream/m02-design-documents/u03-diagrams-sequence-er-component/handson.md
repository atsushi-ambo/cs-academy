# Validate diagrams locally

From this unit folder, run:

```sh
python3 -m unittest discover -s tests -p test_practice.py
```

Expect `OK` after implementing all three functions in `exercises/practice.py`.

Next, generate a Mermaid sequence diagram from tuples in Python:

```python
msgs = [("Client", "API", "POST /pay", False), ("API", "Client", "200 OK", True)]
print("sequenceDiagram")
for src, dst, label, reply in msgs:
    arrow = "-->>" if reply else "->>"
    print(f"    {src}{arrow}{dst}: {label}")
```

Expect valid Mermaid syntax printed to stdout.

## Done

- [ ] All unit tests in `test_practice.py` pass.
- [ ] I generated and inspected a Mermaid sequence diagram snippet.
