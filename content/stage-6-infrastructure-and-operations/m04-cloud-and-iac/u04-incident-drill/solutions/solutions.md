# Solutions

## `diagnose_pod`

Check container waiting reasons (`ImagePullBackOff`/`ErrImagePull`, `CreateContainerConfigError`) first, then `oom_killed`, then `not ready`, and finally `"healthy"`. Time and space are O(1).

## `choose_mitigation`

Return `"monitor"` when healthy, prefer `"rollback"` whenever the previous revision was healthy, otherwise pick `"increase_memory_limit"` for `"oom_killed"` or `"fix_config_and_redeploy"`. Time and space are O(1).

## `summarize_incident`

Single pass over `events` recording the first `"alert"` timestamp, last `"resolved"` timestamp, and total `"alert"` count. Time is O(n) and space is O(1).
