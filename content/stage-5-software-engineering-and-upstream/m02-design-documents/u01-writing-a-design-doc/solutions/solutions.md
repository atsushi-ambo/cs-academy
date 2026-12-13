# Solutions

## `missing_sections`

Extract all level-2 markdown headings (`line.startswith("## ")`), normalize them with `.strip().lower()`, and return every required heading whose lowercase form is absent.

## `rank_alternatives`

Compute each alternative's weighted sum across `weights`, then sort `(name, score)` tuples by `(-score, name)` so higher scores come first and ties break alphabetically.

## `review_blockers`

Use set intersection on `goals` and `non_goals` for scope conflicts, and filter `risks` for `"high"` severity entries with blank mitigations. Return both as sorted lists in a dictionary.
