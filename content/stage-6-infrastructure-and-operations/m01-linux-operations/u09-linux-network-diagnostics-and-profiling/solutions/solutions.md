# Solutions for Linux Network & Performance Diagnostics: Sockets, ethtool Drops, and Profiling

## `detect_nic_drops`

Iterate over the union of keys in `before_stats` and `after_stats`, filtering to names ending in `"dropped"` or `"errors"`. Compute `delta = after_stats.get(key, 0) - before_stats.get(key, 0)`. Raise `ValueError` immediately if any counter decreased (`delta < 0`), since that indicates a reset or wraparound. Record strictly positive deltas, sort them by key, and return `{"has_drops": bool(positive), "deltas": dict(sorted(positive.items()))}`.

## `summarize_socket_states`

Count each socket's `state` into a dictionary and increment `congested` whenever `sock["recv_q"] > 0 or sock["send_q"] > 0`. Sort the state count dictionary by key before returning `{"counts": dict(sorted(counts.items())), "congested": congested}`.

## `find_hot_frames`

Reject `top_k < 1` with `ValueError`. For each sample string, split on `";"`, strip whitespace, and discard empty tokens. Skip completely empty samples so `total` counts only valid stacks. Increment the count of the rightmost frame (`frames[-1]`), return `[]` if `total == 0`, sort by `(-count, frame)` for deterministic tie-breaking, and return the top `top_k` `(frame, percentage)` pairs rounded to one decimal place.
