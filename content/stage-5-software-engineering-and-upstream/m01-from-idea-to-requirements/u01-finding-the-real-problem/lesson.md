# Finding the real problem

## Why & mental model

A team can ship the exact app someone asked for and still leave readers unable to renew after closing. "Build an app" is a **proposed solution**, not the problem. Treat every idea as a **hypothesis**: start from **observations** in support notes, measure the **baseline**, name the failing task, and test a small change against a **measurable acceptance criterion**.

## Flow and framing table

```text
support notes -> deduplicate & count failed tasks -> state the problem -> test a trial
```

| Framing | Focus | Example | Risk |
| --- | --- | --- | --- |
| Solution-first | What to build | "Build a library mobile app" | Builds the wrong thing slowly |
| Problem-first | Who fails & how often | "2 distinct after-hours renewal failures in logs" | Clear baseline; enables cheap trials |

## Worked step-by-step trace

Deduplicate support notes by `incident_id`, then evaluate a trial against both sample size and success threshold:

```python
notes = [("INC-1", "failed"), ("INC-1", "failed"), ("INC-2", "ok"), ("INC-3", "failed")]
distinct_failures = {inc for inc, status in notes if status == "failed"}
print(len(distinct_failures))  # 2 (INC-1 counted once)

outcomes = [True, False, True]
passed = len(outcomes) >= 3 and sum(outcomes) >= 2
print(passed)  # True
```

1. **Deduplicate**: `INC-1` appears twice, so a `set` of failed IDs gives `2` distinct failures, not `3`.
2. **Check trial**: `3 >= 3` attempts meets the minimum **sample**, and `2 >= 2` successes meets the **threshold**.

## Common mistakes & edge cases

- **Counting duplicate tickets**: repeat reports for one `incident_id` inflate the baseline.
- **Tiny sample trap**: `1` success in `1` attempt (`100%`) still fails if the minimum sample size is `3`.
- **Vague goals**: "improve renewals" cannot be tested; set a numeric threshold and sample size.

## Practical & interview takeaway

In product engineering and system-design interviews, always separate the user's observed pain from the suggested implementation before designing architecture—a focused workflow fix often beats a costly rewrite.

## ポイント要約（日本語）

- 「アプリを作る」などの**解決策の案**と、現場で起きている**観察された課題**を混同しない。
- サポート記録は `incident_id` で重複除去（`distinct`）して正確なベースラインを測る。
- 試行の評価は「最小サンプル数」と「達成しきい値」の両方を満たす受け入れ条件で判断する。
