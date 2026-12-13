# Solutions

## `select_pods`

Use `all(pod["labels"].get(k) == v for k, v in selector.items())` to enforce logical AND across all selector labels, then sort the matching Pod names.

## `deployment_status`

Filter Pods by the label selector first, count how many are `"Running"`, and compute `missing` clamped at 0 and `available` as `ready >= desired_replicas`.

## `validate_deployment_manifest`

Check `kind`, validate `type(replicas) is int and replicas >= 0` (excluding booleans), verify a non-empty selector matches `template["labels"]`, and require at least one container.
