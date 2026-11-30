# NAT and the OSI model in practice

## Why

A home gateway can share one outside address across many devices. Replies still need to reach the right device.

## Diagram

```text
10.0.0.7:5000 -- outbound --> gateway -- 203.0.113.8:41000 --> library
10.0.0.7:5000 <-- return   -- gateway <-- 203.0.113.8:41000 --  library
```

The outside arrow labels show the translated source on the way out and the destination on the return.
The gateway uses its table to recover the inside destination.

## Example

```python
returns = {41000: ("10.0.0.7", 5000), 41001: ("10.0.0.8", 5000)}
print(returns[41001][0])
```

Expected output is `10.0.0.8`.

## Common mistakes

Two laptops can use the same inside port. Their IP addresses differ.
The gateway can keep an inside port number when that outside port is free.
A local socket can show a private address even when a peer sees a translated address.
A missing mapping tells you about translation state. It gives no HTTP status.

## At work

When a reply never comes, check the address and port on both sides of the gateway.
A carrier may add its own translation, called CGNAT, after your home gateway.

## Summary

NAPT maps network and transport fields together. The gateway saves the mapping so it can direct replies to the right device.

## Unit checkpoint

Two laptops share an inside port but have different IP addresses. Pick outside ports, then trace both replies. Explain which OSI fields change.

## English model answer

The gateway saves the laptop's endpoint under an outside port. A reply to that port can be sent to the saved endpoint. IP addresses are at layer 3, and TCP or UDP ports are at layer 4.
