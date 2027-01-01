# AI-assisted engineering and coding agent harnesses

> Reference sheet. Learn step by step in `steps.yaml`, then review this page.

## Why a harness matters

An **agent harness** wraps a coding model in deterministic checks: concise instructions, bounded context, least-privilege tool gates, and ordered verification.

```text
AGENTS.md + pruned context
         │
         v
   [agent loop] ──> [tool policy gate] ──> workspace (path-jailed)
         │                                       │
         v                                       v
[diff audit + protected paths] <── [repro -> patch -> test -> runtime]
```

## Concise instructions and context hygiene

- Keep `AGENTS.md` short and durable: exact test commands, source-of-truth paths, and hard safety rules. Encode recurring mistakes as tests or lint checks.
- Pack **pinned** instructions first, then highest-priority signals (failing assertions, tracebacks, target diff). Drop noisy raw logs once `used_tokens` nears `budget_tokens`.

## Repro-first TDD verification loop

Require four strictly ordered events before accepting a patch:
1. `repro_failed` — reproduce the defect with a failing test/command.
2. `patch_applied` — apply the minimal change in scope.
3. `tests_passed` — confirm automated tests pass.
4. `runtime_checked` — verify live CLI, API, or UI behavior.

### Worked trace

In `["patch_applied", "repro_failed", "tests_passed", "runtime_checked"]`, all four names exist, yet `repro_failed` follows `patch_applied`. Checking strict index order catches the skipped repro and rejects the run.

## Least-privilege gates and diff audits

| Control | Check | Failure action |
| --- | --- | --- |
| Tool allowlist | `tool in allowed_tools` | `deny` |
| Workspace jail | `target.resolve().is_relative_to(base)` | `deny` |
| Approval gate | `tool in require_approval and not approved` | `needs_approval` |
| Protected path | `.github/workflows/`, `AGENTS.md`, `infra/prod/` | Flag diff |
| Unsafe pattern | Added `shell=True`, `eval(`, `pytest.mark.skip` | Flag diff |

Common mistakes: checking paths with `startswith` (bypassed by `/repo-evil`), deleting failing assertions, or dumping full logs into every prompt.

## ポイント要約（日本語）

- **指示とコンテキスト**: `AGENTS.md` は短く検証コマンドと制約に絞り、pinned や失敗ログを優先して予算内に詰める。
- **再現ファースト検証**: 再現失敗→修正→テスト通過→実行確認の順序を機械的に検査する。
- **最小権限と差分監査**: `is_relative_to` パス境界、承認ゲート、保護パス・危険パターン検出で安全性を守る。
