# Hands-on at home

Run these read-only DNS queries with dig and an internet connection.

```sh
dig +noall +answer example.com. A
dig +noall +answer example.com. AAAA
dig +noall +comments no-such-host.invalid. A
```

Read the type before the address. A sample answer is `example.com. 120 IN A 192.0.2.40`.
Actual addresses and TTLs vary. An empty answer section can mean the name has no data of that type.
The third command should show `status: NXDOMAIN` on a resolver that returns the reserved invalid-name result.
A local policy or a failure can give a different result.

- [ ] I can find the TTL, type, and address in a reply row.
- [ ] I can find the status in the reply header.
