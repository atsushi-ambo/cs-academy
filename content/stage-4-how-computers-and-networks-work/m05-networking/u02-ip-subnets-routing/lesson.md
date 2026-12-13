# IP addresses, subnets, routing (netns lab in a Linux VM)

## Why

Every packet crossing the internet or a container bridge is forwarded using CIDR prefixes and longest-prefix-match routing tables. Understanding subnets and Linux `netns` demystifies Docker networks, VPCs, and "No route to host" errors.

## Diagram

```text
+-------------------+        veth pair        +-------------------+
|  netns: host1     |                         |  netns: host2     |
|  10.0.1.1/24      | <=====================> |  10.0.1.2/24      |
|  veth1            |                         |  veth2            |
+-------------------+                         +-------------------+
```

## Example

Routing table lookup for `10.0.5.9`:
- `0.0.0.0/0 -> gw-internet` (matches, prefix len 0)
- `10.0.0.0/8 -> gw-corp` (matches, prefix len 8)
- `10.0.5.0/24 -> gw-lab` (matches, prefix len 24 -> **wins**)

## Common mistakes

- Forgetting that `/24` has 254 usable host addresses (not 256), because `.0` is network and `.255` is broadcast.
- Assuming route order in a table matters; routers pick the **longest prefix match**, not the first match.
- Forgetting `ip link set ... up` or `net.ipv4.ip_forward=1` in a Linux netns lab.

## Real-world use

Cloud VPC route tables, Kubernetes pod networking, and Linux container engines all build isolated network namespaces connected by veth pairs and CIDR routes.

## Summary

CIDR splits an IPv4 address into network and host bits; hosts talk directly within their subnet and forward external traffic via longest-prefix-match routing tables.
