def eval_ast(node, env):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "var":
        name = node[1]
        if name not in env:
            raise NameError(f"Undefined variable: {name}")
        return env[name]
    if tag == "binop":
        op = node[1]
        left = eval_ast(node[2], env)
        right = eval_ast(node[3], env)
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "//":
            return left // right
        raise ValueError(f"Unknown operator: {op}")
    if tag == "let":
        val = eval_ast(node[2], env)
        return eval_ast(node[3], {**env, node[1]: val})
    if tag == "if":
        if eval_ast(node[1], env) != 0:
            return eval_ast(node[2], env)
        return eval_ast(node[3], env)
    raise ValueError(f"Unknown node: {tag}")


def run_program(statements):
    def ev(node, env):
        tag = node[0]
        if tag == "num":
            return node[1]
        if tag == "var":
            if node[1] not in env:
                raise NameError(f"Undefined variable: {node[1]}")
            return env[node[1]]
        if tag == "binop":
            op, a, b = node[1], ev(node[2], env), ev(node[3], env)
            if op == "+":
                return a + b
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            if op == "//":
                return a // b
            raise ValueError(f"Unknown operator: {op}")
        if tag == "let":
            return ev(node[3], {**env, node[1]: ev(node[2], env)})
        if tag == "if":
            return ev(node[2], env) if ev(node[1], env) != 0 else ev(node[3], env)
        raise ValueError(f"Unknown node: {tag}")

    env = {}
    last = None
    for stmt in statements:
        if stmt[0] == "assign":
            val = ev(stmt[2], env)
            env[stmt[1]] = val
            last = val
        elif stmt[0] == "expr":
            last = ev(stmt[1], env)
        else:
            raise ValueError(f"Unknown statement: {stmt[0]}")
    return (last, env)


def eval_with_closures(node, env):
    tag = node[0]
    if tag == "num":
        return node[1]
    if tag == "var":
        if node[1] not in env:
            raise NameError(f"Undefined variable: {node[1]}")
        return env[node[1]]
    if tag == "binop":
        op = node[1]
        a = eval_with_closures(node[2], env)
        b = eval_with_closures(node[3], env)
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "//":
            return a // b
        raise ValueError(f"Unknown operator: {op}")
    if tag == "let":
        val = eval_with_closures(node[2], env)
        return eval_with_closures(node[3], {**env, node[1]: val})
    if tag == "if":
        if eval_with_closures(node[1], env) != 0:
            return eval_with_closures(node[2], env)
        return eval_with_closures(node[3], env)
    if tag == "fn":
        return ("closure", node[1], node[2], dict(env))
    if tag == "call":
        fn_val = eval_with_closures(node[1], env)
        if not (isinstance(fn_val, tuple) and len(fn_val) == 4 and fn_val[0] == "closure"):
            raise TypeError("Attempted to call non-closure value")
        _, param, body, captured = fn_val
        arg_val = eval_with_closures(node[2], env)
        return eval_with_closures(body, {**captured, param: arg_val})
    raise ValueError(f"Unknown node: {tag}")
