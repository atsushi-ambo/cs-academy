# Solutions

## `validate_design_doc`

Checking sections in a fixed canonical order makes validation output deterministic and easy to surface in CI.
For k required sections and m total list items, this runs in O(k + m) time and O(k) extra space.

## `error_budget_minutes`

Rejecting out-of-range availability percentages or non-positive windows prevents silent nonsense budgets.
This runs in O(1) time and O(1) space.

## `score_architecture_options`

Using `scores.get(criterion, 0)` avoids `KeyError` when an option omits a criterion, and sorting by `(-score, name)` breaks ties deterministically.
For n options and c criteria, this takes O(n * c + n log n) time and O(n) extra space.
