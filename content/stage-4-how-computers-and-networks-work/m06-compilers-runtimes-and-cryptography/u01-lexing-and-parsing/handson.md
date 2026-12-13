# Hands-on

Save this script as `parse_demo.py` in a scratch directory and run `python3 parse_demo.py`.

```python
def tokenize(src):
    tokens, i = [], 0
    while i < len(src):
        if src[i].isspace():
            i += 1
        elif src[i].isdigit():
            s = i
            while i < len(src) and src[i].isdigit():
                i += 1
            tokens.append(("NUM", int(src[s:i])))
        else:
            tokens.append(("OP", src[i]))
            i += 1
    return tokens

print(tokenize("1 + 2 * (3 + 4)"))
```

Expected output

```text
[('NUM', 1), ('OP', '+'), ('NUM', 2), ('OP', '*'), ('OP', '('), ('NUM', 3), ('OP', '+'), ('NUM', 4), ('OP', ')')]
```

Try an expression like `"10 - 3 - 2"` and sketch the left-associative AST by hand.
