# Solutions and Explanations

## 1. `pack_context_budget`

```python
def pack_context_budget(items, budget_tokens):
    if type(budget_tokens) is not int or budget_tokens < 0:
        raise ValueError("invalid context budget")
    for item in items:
        tokens = item.get("tokens")
        priority = item.get("priority")
        if type(tokens) is not int or tokens < 0 or type(priority) is not int:
            raise ValueError("invalid context budget")
    ordered = sorted(
        items,
        key=lambda item: (not item.get("pinned", False), -item["priority"], item["id"]),
    )
    kept, dropped, used = [], [], 0
    for item in ordered:
        if used + item["tokens"] <= budget_tokens:
            kept.append(item["id"])
            used += item["tokens"]
        else:
            dropped.append(item["id"])
    return {
        "kept": kept,
        "dropped": dropped,
        "used_tokens": used,
        "remaining_tokens": budget_tokens - used,
    }
```

- Sorting by `(not pinned, -priority, id)` guarantees pinned rules come first, followed by highest priority with deterministic alphabetical tie-breaking.
- Using `type(value) is int` rejects booleans (`True`/`False`) that would otherwise pass `isinstance(..., int)`.

## 2. `evaluate_tool_policy`

```python
def evaluate_tool_policy(call, workspace, allowed_tools, require_approval):
    from pathlib import Path

    tool = call.get("tool") if isinstance(call, dict) else None
    if not isinstance(tool, str) or not tool.strip() or not isinstance(workspace, str) or not workspace.strip():
        raise ValueError("invalid tool call")
    if tool not in allowed_tools:
        return {"decision": "deny", "reason": "tool_not_allowed"}
    raw_path = call.get("path")
    if raw_path is not None:
        base = Path(workspace).resolve()
        target = (base / raw_path).resolve()
        if not target.is_relative_to(base):
            return {"decision": "deny", "reason": "path_outside_workspace"}
    if tool in require_approval and not call.get("approved", False):
        return {"decision": "needs_approval", "reason": "approval_required"}
    return {"decision": "allow", "reason": "ok"}
```

- Checking `allowlist -> path boundary -> approval gate` ensures disallowed or escaping calls are denied immediately even if `approved=True`.
- `Path.resolve().is_relative_to(base)` blocks both `..` traversal and sibling-prefix bypasses like `/repo-evil`.

## 3. `audit_agent_diff`

```python
def audit_agent_diff(changed_paths, diff_text, verification_events):
    if (
        not isinstance(diff_text, str)
        or not isinstance(changed_paths, (list, tuple))
        or not isinstance(verification_events, (list, tuple))
        or not all(isinstance(p, str) for p in changed_paths)
        or not all(isinstance(e, str) for e in verification_events)
    ):
        raise ValueError("invalid audit input")

    findings = set()
    if any(
        p == "AGENTS.md" or p.startswith(".github/workflows/") or p.startswith("infra/prod/")
        for p in changed_paths
    ):
        findings.add("protected_path_modified")

    added = [
        line for line in diff_text.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    ]
    removed = [
        line for line in diff_text.splitlines()
        if line.startswith("-") and not line.startswith("---")
    ]

    unsafe_tokens = ("shell=True", "eval(", "pytest.mark.skip")
    if any(tok in line for line in added for tok in unsafe_tokens):
        findings.add("unsafe_code_pattern")

    has_removed_assert = any("assert " in line or "self.assert" in line for line in removed)
    has_added_assert = any("assert " in line or "self.assert" in line for line in added)
    if has_removed_assert and not has_added_assert:
        findings.add("assertion_removed")

    required = ["repro_failed", "patch_applied", "tests_passed", "runtime_checked"]
    if not all(ev in verification_events for ev in required):
        findings.add("incomplete_verification")
    else:
        positions = [verification_events.index(ev) for ev in required]
        if positions != sorted(positions) or len(set(positions)) != len(positions):
            findings.add("incomplete_verification")

    return {"approved": not findings, "findings": sorted(findings)}
```

- Ignoring `+++` and `---` diff headers avoids false positives when checking added or removed code lines.
- Verifying strict index order catches runs that skipped repro-first TDD even if all four event names eventually appeared.
