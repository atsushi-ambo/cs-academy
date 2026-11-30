# Solutions

## `actionable_note`

The check ensures fields exist and have text. It cannot judge the quality of that text. Stripping takes O(c) time and up to O(c) temporary space for c characters across the checked fields.

## `open_blockers`

The loop preserves review order and filters each row once. It takes O(n) time and O(k) space for k blocker IDs.

## `review_status`

A blocker wins even if the unchecked claim came first. A flag remembers whether any other check is needed. The scan costs O(n) time and O(1) extra space.

## Next practice

- Review a Minimum Age Check
- Respond to an Unverified Log Claim
