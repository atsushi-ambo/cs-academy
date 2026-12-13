# Solutions

## `next_interval_run`

Validate integer timestamps and positive `interval_sec`. If `last_run_ts + interval_sec` is already strictly in the future (`> now_ts`), return it directly; otherwise skip missed past intervals using `((now_ts - last_run_ts) // interval_sec + 1)` so the returned tick is always aligned to `last_run_ts + k * interval_sec > now_ts`. Runs in O(1) time.

## `acquire_task_lease`

Validate arguments and ensure `task_id` exists. Allow claiming only when `status == "pending"` or when `status == "running"` and `lease_until <= now_ts` (previous lease expired). On success, set `status = "running"`, `owner = worker_id`, and `lease_until = now_ts + lease_sec`, returning `True`; otherwise return `False` without mutating. Runs in O(1) time.

## `schedule_retry_or_dlq`

Validate integer bounds (`attempt >= 1`, `max_attempts >= 1`, `max_delay_sec >= base_delay_sec > 0`, `now_ts >= 0`). If `attempt >= max_attempts`, transition `task` to `"dlq"` with `next_run_ts = None`. Otherwise compute capped exponential backoff `min(max_delay_sec, base_delay_sec * 2 ** (attempt - 1))`, schedule `next_run_ts = now_ts + delay`, and set `status = "pending"`. Runs in O(1) time.

## Next practice

- Add deterministic or pseudo-random jitter (`random.uniform(0, delay)`) to spread retry bursts
- Build a min-heap (`heapq`) dispatcher that pops all tasks with `next_run_ts <= now_ts`
