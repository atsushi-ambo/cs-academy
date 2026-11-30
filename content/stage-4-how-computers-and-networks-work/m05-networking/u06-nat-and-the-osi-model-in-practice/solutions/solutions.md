# Solutions

## `choose_port`

Starting at the lowest port makes the allocation deterministic. This is a small model with one shared outside IP and one protocol.

O(p) expected time for p ports checked, using dictionary membership. O(1) extra space.

## `deliver_reply`

An outside port alone does not give a match if the packet was sent to a different IP.

O(1) expected time using a dictionary, and O(1) extra space. Endpoint lengths are bounded.

## `reuse_port`

A unique endpoint match lets the sender reuse the active translation.

O(n) time for n mappings and O(1) extra space. A production system can keep a separate index.

## Next practice

- Outside Port Reuse
- Two Clients with the Same Source Port
