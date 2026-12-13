# Lexing and parsing (tokens and ASTs)

## Why

Before a language runtime can evaluate or compile code, it must convert a flat string of characters into a tree that makes structure and precedence explicit.

## Two stages

1. **Lexer (`tokenize`)**: groups characters into typed **tokens** (`("NUM", 42)`, `("OP", "+")`) and skips whitespace.
2. **Parser (`parse_expr`)**: applies a recursive-descent **grammar** to build an **AST**:

```text
expr   -> term ( ('+' | '-') term )*
term   -> factor ( ('*' | '/') factor )*
factor -> NUM | '(' expr ')'
```

Higher-precedence operations (`*`, `/`) live deeper in the tree so they are evaluated before `+` and `-`.

## Common mistakes

- Using right-recursion (`right = expr()`) for `-` or `/`, which makes `10 - 3 - 2` parse as `10 - (3 - 2) = 9`.
- Forgetting to check `pos == len(tokens)` after parsing the top-level expression, silently ignoring trailing garbage.
- Failing to validate the closing `)` in parenthesized expressions.

## Model explanation

A lexer turns raw characters into typed tokens while discarding whitespace, keeping low-level scanning details out of the grammar. The parser then consumes tokens to validate structure and build an AST. Splitting recursive descent into expr, term, and factor functions encodes operator precedence so higher-precedence operations sit deeper in the AST.
