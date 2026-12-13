def tokenize(src):
    tokens = []
    i = 0
    n = len(src)
    while i < n:
        ch = src[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit():
            start = i
            while i < n and src[i].isdigit():
                i += 1
            tokens.append(("NUM", int(src[start:i])))
        elif ch in "+-*/()":
            tokens.append(("OP", ch))
            i += 1
        else:
            raise ValueError(f"Unexpected character: {ch!r}")
    return tokens


def parse_expr(tokens):
    pos = 0

    def expr():
        nonlocal pos
        node = term()
        while pos < len(tokens) and tokens[pos][0] == "OP" and tokens[pos][1] in "+-":
            op = tokens[pos][1]
            pos += 1
            node = ("binop", op, node, term())
        return node

    def term():
        nonlocal pos
        node = factor()
        while pos < len(tokens) and tokens[pos][0] == "OP" and tokens[pos][1] in "*/":
            op = tokens[pos][1]
            pos += 1
            node = ("binop", op, node, factor())
        return node

    def factor():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("Unexpected end of tokens")
        kind, val = tokens[pos]
        if kind == "NUM":
            pos += 1
            return ("num", val)
        if kind == "OP" and val == "(":
            pos += 1
            node = expr()
            if pos >= len(tokens) or tokens[pos] != ("OP", ")"):
                raise ValueError("Missing closing parenthesis")
            pos += 1
            return node
        raise ValueError(f"Unexpected token: {tokens[pos]!r}")

    ast = expr()
    if pos != len(tokens):
        raise ValueError(f"Trailing token: {tokens[pos]!r}")
    return ast


def format_ast(node):
    if node[0] == "num":
        return str(node[1])
    return f"({node[1]} {format_ast(node[2])} {format_ast(node[3])})"
