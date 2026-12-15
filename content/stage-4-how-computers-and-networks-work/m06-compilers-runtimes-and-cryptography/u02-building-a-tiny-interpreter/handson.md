# Hands-on

Save this script as `interp_demo.py` in a scratch directory and run `python3 interp_demo.py`.

```python
def ev(node, env):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "var":
        return env[node[1]]
    if tag == "binop":
        a, b = ev(node[2], env), ev(node[3], env)
        return a + b if node[1] == "+" else a * b
    if tag == "let":
        return ev(node[3], {**env, node[1]: ev(node[2], env)})
    if tag == "fn":
        return ("closure", node[1], node[2], dict(env))
    if tag == "call":
        _, param, body, captured = ev(node[1], env)
        return ev(body, {**captured, param: ev(node[2], env)})

ast = (
    "let", "base", ("num", 10),
    ("let", "add_base", ("fn", "n", ("binop", "+", ("var", "base"), ("var", "n"))),
        ("let", "base", ("num", 100), ("call", ("var", "add_base"), ("num", 5))))
)
print(ev(ast, {}))
```

Expected output

```text
15
```

Change `captured` to `env` on the `call` return line temporarily to see dynamic scoping return `105`, then change it back.
