# Solutions

## `probe_action`

Return `"healthy"` until consecutive failures reach `threshold`. Once at or above threshold, readiness probes remove the Pod from Service endpoints while liveness and startup probes restart the container. Time and space are O(1).

## `can_schedule_pod`

Both CPU millicores and memory MiB on the node must be greater than or equal to the Pod's requests. Time and space are O(1).

## `classify_container_status`

Check running (`None`) and clean exit (`0`) first, then `oom_killed` or exit code `137`, then `restart_count >= 3` for crash loops, and finally `"error"`. Time and space are O(1).
