# Building a tiny interpreter

## Why

A **tree-walk evaluator** turns an AST into running behavior in a few dozen lines of code, revealing how variables, scopes, conditionals, and closures actually work inside language runtimes.

## Core ideas

- **Environment**: a dict mapping variable names to values.
- **Shadowing & lexical scope**: `let` creates `{**env, name: val}` so inner bindings never mutate outer scopes.
- **Short-circuiting `if`**: evaluate the condition first, then evaluate only the chosen branch.
- **Closures**: `("fn", param, body)` returns `("closure", param, body, dict(env))` so free variables always resolve in the definition-time environment.

## Common mistakes

- Mutating `env` in place during `let`, leaking local bindings to sibling expressions.
- Eagerly evaluating both branches of `if` before checking the condition.
- Evaluating a closure body in the caller's `env` (dynamic scoping) instead of `captured_env` (lexical scoping).

## Model explanation

A closure pairs a function's parameter and body with a snapshot of the environment active when the function was defined. Under lexical scoping, calling the closure looks up free variables in that captured definition-time environment rather than the caller's environment. By contrast, dynamic scoping would resolve free variables in the caller's scope, causing outer re-bindings to change the function's behavior.
