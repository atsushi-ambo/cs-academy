# Solutions

## `tokenize`

Scan `src` linearly, skipping whitespace, grouping consecutive digits into `("NUM", int(...))`, accepting `"+-*/()"` as `("OP", ch)`, and raising `ValueError` on any other character. Time is O(n).

## `parse_expr`

Implement recursive descent with `expr`, `term`, and `factor` using `while` loops for left-associative binary operators. After `expr()` returns, verify `pos == len(tokens)` so trailing tokens raise `ValueError`. Time is O(n).

## `format_ast`

Recursively render leaf `("num", v)` as `str(v)` and `("binop", op, left, right)` as `f"({op} {left} {right})"`. Time is O(number of nodes).
