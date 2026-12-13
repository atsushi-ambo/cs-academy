# Solutions

## `parse_unit_section`

Track the active `[Section]` header as you scan lines. Skipping comments (`#`, `;`) and splitting on the first `=` preserves values that contain `=` (such as `Environment=KEY=VAL`). Time is O(n) in the number of lines.

## `filter_journal`

Because syslog priorities decrease as severity increases (0 is most severe), filtering with `priority <= min_priority` matches `journalctl -p`. Time is O(n) in the number of log entries.

## `service_health`

Check `restarts >= max_restarts` first so a rapidly restarting unit is flagged as `"crashloop"` even if it briefly reports running. Time and extra space are O(1).
