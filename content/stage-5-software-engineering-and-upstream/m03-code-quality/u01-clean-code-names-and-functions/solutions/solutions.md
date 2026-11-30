# Solutions

## `needs_retry`

Both checks describe the retry policy. The decision costs O(1) time and O(1) space.

## `retry_label`

The function turns a policy result into text. Both the time and space cost are O(1).

## `retry_report`

The report joins the supplied decisions and labels. With constant-time rules, n jobs take O(n) time and O(n) output space.

## Next practice

- Name a Log Duration
- Share a Backup Policy
