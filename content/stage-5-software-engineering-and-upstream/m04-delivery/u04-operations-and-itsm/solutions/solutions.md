# Solutions

## `incident_priority`

Map `"high"`, `"medium"`, and `"low"` to scores `3`, `2`, and `1`, raising `ValueError` for unknown inputs. Sum the two scores to assign `P1` (6), `P2` (5), `P3` (3–4), or `P4` (2).

## `incident_metrics`

Return `{"mttr": 0.0, "breached_ids": []}` for an empty list. Otherwise compute `resolved_min - detected_min` for each incident, average and round to 2 decimals for MTTR, and collect sorted IDs whose duration strictly exceeds their priority's SLA limit.

## `approved_changes`

When `freeze_active` is True, permit only `"emergency"` changes. Otherwise allow `"standard"` and `"emergency"` changes unconditionally, and `"normal"` changes only when `reviewed` is True.
