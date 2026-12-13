# Solutions

## `select_pv_for_pvc`

Filter for Available PVs that match `storage_class`, support `access_mode`, and have at least `request_gi` capacity, then pick the minimum by `(capacity_gi, name)`. Time is O(n) for n PVs.

## `stateful_pod_dns`

Format `<sts_name>-<ordinal>.<service_name>.<namespace>.svc.cluster.local`. Time and space are O(1).

## `reclaim_outcome`

Keep the PV `"Bound"` while the PVC exists; once deleted, map `"Retain"` to `"Released"`, `"Delete"` to `"Deleted"`, and other policies to `"Available"`. Time and space are O(1).
