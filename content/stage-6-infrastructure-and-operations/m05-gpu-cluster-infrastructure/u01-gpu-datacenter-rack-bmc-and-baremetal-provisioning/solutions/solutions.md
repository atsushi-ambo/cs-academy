# Solutions for GPU Datacenter Foundations: Racks, Liquid Cooling, BMC/Redfish, and PXE Provisioning

## `check_rack_power_redundancy`

Sum `nodes_kw` and round to two decimal places to avoid floating-point drift. Under a single feed loss, the weaker feed (`min(feed_a_limit_kw, feed_b_limit_kw)`) must carry the entire rack load. Compare `total_kw <= surviving_limit` for `survives_single_feed_loss`, and return `round(surviving_limit - total_kw, 2)` as `headroom_kw`.

## `audit_golden_bom`

For each node in `inventory`, inspect every component in `expected_bom`. Separate components that are absent (`missing`, sorted alphabetically) from those present with a different version (`mismatched`, storing `actual` and `expected`). Nodes with neither go into the sorted `compliant` list; all others are recorded under `drift`.

## `plan_provisioning_resume`

Define the six-stage pipeline inside the function. For each node, validate `stage` first and raise `ValueError` on any unknown stage—even if `failed` is `True`. Next route failed nodes to `quarantined`, healthy `in_service` nodes to `ready`, and all other nodes to `resume_at` with the next stage in the pipeline. Sort `ready` and `quarantined` for deterministic output.
