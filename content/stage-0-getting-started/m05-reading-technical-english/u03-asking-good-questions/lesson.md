# Asking good questions (to people and to AI)

## Why
A vague question like "My Python script doesn't work" wastes time for both teammates and AI. A clear, structured question often gets you an accurate answer on the very first reply.

## Map
```text
Good question = 4 parts + no secrets
  1. Goal:     What you are trying to do
  2. Repro:    Minimal reproducible example (smallest code + command)
  3. Expected: What you expected to happen
  4. Actual:   Exact output or full traceback
```

## Example
Bad: "My loop is broken, please fix."
Good: "Goal: sum positive numbers. Repro: `sum([1, -2, 3])` in Python 3.13. Expected: `4`. Actual: `2` because negative numbers are included."

## Common mistake
Pasting `.env` files, API keys, or passwords into a chat window, or accepting an AI's answer without running it to **verify** that it actually works.

## At work
Half the time, shrinking your bug into a **minimal reproducible example** reveals the fix before you even send the message.

## Summary
Share goal, minimal repro, expected result, and actual output. Always redact secrets first, and always verify AI suggestions by running tests.
