# Solutions

## `eval_ast`

Dispatch on `node[0]`. Look up variables in `env` (raising `NameError` when missing), evaluate only the selected branch of `if`, and create a fresh `{**env, name: val}` dict for `let` so outer bindings stay untouched.

## `run_program`

Maintain a mutable `env = {}` across statements. Each `assign` updates `env[name]` and `last`; each `expr` updates `last`. Return `(last, env)`.

## `eval_with_closures`

Extend `eval_ast` so `("fn", param, body)` captures `dict(env)` into a closure tuple, and `("call", fn_expr, arg_expr)` validates the closure and evaluates `body` in `{**captured, param: arg_val}`.
