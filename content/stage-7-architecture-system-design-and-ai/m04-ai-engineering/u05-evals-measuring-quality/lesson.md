# Evals: measuring quality

## Why this matters

Prompt edits and model upgrades can silently break working behavior. Automated evals turn quality
from "looks good to me" into repeatable numbers you can gate in CI.

## The eval loop

```text
golden dataset -> run prompt v1 & v2 -> deterministic / judge graders -> metrics + regression diff
```

Use fast deterministic graders wherever rules can be checked directly. When open-ended quality
matters, pair a clear rubric with strict JSON parsing so invalid judge responses fail closed.

## Example

```python
base = {"c1": True, "c2": False, "c3": False}
cand = {"c1": False, "c2": True, "c3": True}
regressions = sorted(k for k in base if base[k] and not cand[k])
improvements = sorted(k for k in base if not base[k] and cand[k])
print("regressions:", regressions, "improvements:", improvements)
```

This prints `regressions: ['c1'] improvements: ['c2', 'c3']`. Even with a net gain of `+1`, the
diff highlights `c1` for review before release.

## Common mistakes

- Relying on overall pass rate on imbalanced datasets where recall can quietly drop to `0.0`.
- Using `isinstance(score, int)` without excluding `bool`, which lets `True` pass as score `1`.
- Ignoring invalid JSON from an LLM judge instead of failing closed.

## At work

Store your golden dataset in version control alongside your prompt templates. Whenever a user
reports a production failure, add a minimal reproduction case to the golden set so the bug cannot
return unnoticed.

## Summary

Prefer deterministic graders first, track precision/recall alongside pass rate, diff every version
for per-case regressions, and validate LLM judge outputs strictly.

### Model answer

Overall pass rate can rise even while a new prompt breaks critical cases that used to pass, so
tracking per-case regressions prevents silent quality drops. Strictly validating LLM-as-a-judge
JSON ensures malformed replies or out-of-range scores fail closed instead of corrupting evaluation
metrics.
