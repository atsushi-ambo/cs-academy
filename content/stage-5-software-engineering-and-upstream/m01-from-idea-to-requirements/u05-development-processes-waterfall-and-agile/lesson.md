# Development processes: waterfall and agile

## Why & mental model

When a help desk wants fewer repeat calls, the team needs a structured way to decide what to build and verify releases. **Waterfall** advances through sequential stages separated by **phase gates** (formal sign-offs). **Agile** delivers small usable **slices** in short **iterations** so real user feedback reshapes the **backlog** early.

## Diagram and comparison

```text
Waterfall:  define -> design -> build -> test -> release -> support   (phase gates)
Agile:      pick slice -> build & test -> show -> learn -> pick again
```

| Dimension | Waterfall | Agile |
| --- | --- | --- |
| Best fit | Fixed specs; high safety/compliance | Evolving needs; high uncertainty |
| Feedback timing | Late (after full build) | Early (every iteration demo) |
| Cost of change | High after phase sign-off | Lower via backlog re-ordering |
| Release control | Formal phase gate | Automated checks + release gate |

## Worked step-by-step trace

Suppose your iteration **budget** is `4` points and the backlog starts with `t1` (cost `3`) and `t2` (cost `2`):

```python
points_left = 4
first_task_cost = 3
points_left -= first_task_cost
print(points_left)  # 1
```

1. **Plan within budget**: picking `t1` leaves `1` point, so `t2` (cost `2`) does not fit this iteration.
2. **Demo early**: show the call-group slice to help-desk staff before building `t2`.
3. **Update next plan**: if agents report note links break on handoff, prioritize fixing links in the next backlog instead of blindly starting `t2`.

## Common mistakes & edge cases

- **Short cycles without feedback**: iterating without showing real users just repeats the wrong assumption faster.
- **Confusing "built" with "released"**: even Agile slices must pass release checks (e.g., verifying call groups still link to the right notes).
- **Overstuffing capacity**: exceeding the point budget squeezes testing and accumulates bugs.

## Practical & interview takeaway

Strong teams blend both: Agile vertical slices for fast learning, plus lightweight phase gates for security, migrations, and release checks. In interviews, tie process choice to requirement uncertainty and cost of late changes.

## ポイント要約（日本語）

- **ウォーターフォール**はフェーズゲートで段階ごとに確認し、仕様が固定された開発に向く。
- **アジャイル**は小さなスライスを短い反復で試し、フィードバックで次のバックログを修正する。
- 見積もり上限（`budget`）を守ること、アジャイルでも**リリース前検証**を省かないことが重要。
