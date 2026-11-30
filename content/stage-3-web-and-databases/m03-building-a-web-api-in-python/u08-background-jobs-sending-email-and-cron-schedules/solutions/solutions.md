# Solutions

## `enqueue_once`

A seen ID can survive an empty queue. The same address can receive separate jobs with different IDs.
Set lookup and add cost O(1) on average for fixed-size keys. Append is amortized O(1).
New jobs use one queue entry and one ID entry each.

## `cron_matches`

Split the fields. Reject a fixed hour mismatch. Then handle the wildcard, step, or fixed minute.
For n characters in the schedule, splitting costs O(n) time and space. Each field check uses bounded clock values.

## `work_once`

Look at the oldest job without removing it. On acceptance, remove it. On failure, leave it available.
Reading the front costs O(1). Removing the front of a list shifts n remaining entries, so it costs O(n) time.
The worker uses O(1) extra space besides the send call. Real workers also use wait times and retry limits.

## Next practice

- A delayed retry with a time limit
- One digest per schedule window
