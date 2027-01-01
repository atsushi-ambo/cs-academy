"""Exercises for "AI-assisted engineering and coding agent harnesses".

Replace each `raise NotImplementedError` with your solution.
"""


def pack_context_budget(items, budget_tokens):
    """Select context items within `budget_tokens`, pinned and highest priority first.

    Each item is a dict with:
      - "id": non-empty str
      - "tokens": non-negative int (not bool)
      - "priority": int (not bool, higher = more important)
      - "pinned": optional bool (default False)

    Do not mutate `items`.

    Validate:
      - `budget_tokens` is int (not bool) and >= 0
      - each item has non-negative int "tokens" (not bool) and int "priority" (not bool)
    Raise ValueError("invalid context budget") otherwise.

    Sort candidates by (not item.get("pinned", False), -item["priority"], item["id"]).
    Greedily add an item if `used_tokens + item["tokens"] <= budget_tokens`;
    otherwise record its id in `dropped`.

    Return:
      {
        "kept": kept_ids,
        "dropped": dropped_ids,
        "used_tokens": used_tokens,
        "remaining_tokens": budget_tokens - used_tokens,
      }
    """
    raise NotImplementedError


def evaluate_tool_policy(call, workspace, allowed_tools, require_approval):
    """Enforce allowlist, workspace boundary, and approval gate for a tool call.

    `call` is a dict containing:
      - "tool": non-empty str
      - "path": optional str or None
      - "approved": optional bool (default False)

    Validate that `call["tool"]` and `workspace` are non-empty strings;
    otherwise raise ValueError("invalid tool call").

    Rules (evaluated in order):
      1. If tool not in allowed_tools:
         {"decision": "deny", "reason": "tool_not_allowed"}
      2. If call.get("path") is not None:
         Resolve base = Path(workspace).resolve() and
         target = (base / call["path"]).resolve().
         If not target.is_relative_to(base):
           {"decision": "deny", "reason": "path_outside_workspace"}
      3. If tool in require_approval and not call.get("approved", False):
         {"decision": "needs_approval", "reason": "approval_required"}
      4. Otherwise:
         {"decision": "allow", "reason": "ok"}
    """
    from pathlib import Path

    raise NotImplementedError


def audit_agent_diff(changed_paths, diff_text, verification_events):
    """Audit changed paths, unified diff text, and ordered verification events.

    Validate that `diff_text` is a str, and `changed_paths` and
    `verification_events` are lists/tuples of str; otherwise raise
    ValueError("invalid audit input").

    Collect unique findings:
      - "protected_path_modified": any path equals "AGENTS.md", starts with
        ".github/workflows/", or starts with "infra/prod/".
      - "unsafe_code_pattern": any added line (starts with "+" and not "+++")
        contains "shell=True", "eval(", or "pytest.mark.skip".
      - "assertion_removed": any removed line (starts with "-" and not "---")
        contains "assert " or "self.assert" while NO added line contains
        "assert " or "self.assert".
      - "incomplete_verification": the four events
        ["repro_failed", "patch_applied", "tests_passed", "runtime_checked"]
        do not all appear in `verification_events` in strictly increasing index order.

    Return:
      {"approved": len(findings) == 0, "findings": sorted(findings)}
    """
    raise NotImplementedError
