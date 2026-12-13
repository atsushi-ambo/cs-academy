# Solutions

## `startup_order`

Kahn's topological sort with alphabetical tie-breaking repeatedly schedules the lexicographically smallest service whose dependencies are all satisfied. If no service is ready while unscheduled services remain, a dependency cycle exists and `ValueError` is raised.

## `validate_compose_service`

Inspect environment values for container-loopback database URLs, and for PostgreSQL images verify both `healthcheck` and persistent `volumes` are configured.

## `parse_port_mappings`

Split on `:` to distinguish the 2-part (`host_port:container_port`, defaulting to `0.0.0.0`) and 3-part (`host_ip:host_port:container_port`) formats, rejecting malformed entries with `ValueError`.
