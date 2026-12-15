# Solutions

## `ip_in_subnet`

Parse the CIDR block with `ipaddress.ip_network(cidr, strict=False)` and check membership of `ipaddress.ip_address(ip)`. Time and space are O(1).

## `evaluate_iam`

Scan every statement: if both action and resource match (exact or trailing `*` prefix), an explicit `"Deny"` returns `"deny"` immediately, while `"Allow"` sets `allowed = True`. If no explicit deny matched, return `"allow"` if allowed else `"deny"` (implicit deny). Time is O(s * p).

## `security_group_allows`

Parse `source_ip` once and check each rule for matching protocol, inclusive port range, and CIDR containment. Return `True` on the first match, else `False`. Time is O(r) for r rules.
