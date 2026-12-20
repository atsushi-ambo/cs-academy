# Code review: giving and receiving

## Why & mental model

A one-character bug (`>` vs `>=`) can hide a critical disk alert. **Code review** catches defects before users depend on a **patch**. Every actionable review note states **Location** (where), **Evidence** (failing input and effect), and **Request** (what to change or prove), tagged with **severity** (`blocker` vs `suggestion`).

## Workflow and triage table

```text
patch -> review claim -> check against requirement & test -> reply -> confirm & approve
```

| Label / State | Meaning | Action |
| --- | --- | --- |
| `blocker` | Confirmed bug or broken requirement | Must fix before approval |
| `potential blocker` | Unverified claim (e.g., AI comment) | Verify with spec or test first |
| `suggestion` | Optional clarity/style improvement | Author decides |
| AI claim state | `unchecked` -> `confirmed` or `rejected` | Human verifies before acting |

## Worked step-by-step trace

Suppose the spec requires alerting when disk usage reaches `90%`, and a patch writes `used > 90`:

```python
used = 90
expected = True            # spec: alert at >= 90%
actual = used > 90         # patch bug!
print(actual == expected)  # False
```

1. **Verify & write note (`blocker`)**: *"In `alert.py:14`, `used > 90` returns `False` for `used == 90`, hiding 90% disk alerts. Please change to `used >= 90` and add a boundary test."*
2. **Author replies**: fixes to `>=`, runs `test_alert_at_90`, and names the passing test in the reply.
3. **Confirm**: reviewer checks the updated diff and test result, marks the finding `resolved`, and approves.

## Common mistakes & edge cases

- **Vague notes ("fix this")**: gives the author no location, failing input, or requirement to check.
- **Blindly trusting AI review claims**: an LLM comment can sound convincing while being wrong. Keep it `unchecked` until verified against the requirement and a test.
- **Blocking on personal style**: use `suggestion` for non-critical preferences so reviews stay fast and fair.

## Practical & interview takeaway

Effective reviews focus on observable behavior, edge cases, and shared clarity—not ego. When giving feedback, attach failing input and user impact; when replying, cite the exact test or requirement you checked.

## ポイント要約（日本語）

- レビュー指摘は **Location（場所）・Evidence（根拠となる入力と影響）・Request（依頼）** の3点を明記する。
- 修正必須の **blocker** と任意の **suggestion** を分け、好みを理由に承認を止めない。
- AI の指摘も `unchecked` として扱い、要件とテストで確かめて `confirmed` / `rejected` を判断する。
