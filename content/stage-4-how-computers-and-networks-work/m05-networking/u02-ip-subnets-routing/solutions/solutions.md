# Practice solutions

## `same_subnet`

Construct `IPv4Network(f"{ip_a}/{prefix_len}", strict=False)` and check `IPv4Address(ip_b) in net`.

## `route_lookup`

Parse `dst_ip` as an `IPv4Address`, test every `(cidr, hop)` entry with `addr in net`, and return the `hop` whose matching `net.prefixlen` is largest (or `None` if no route matches).
