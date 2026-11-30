# Entity relationships

## Why

A diagram helps an ops team agree on how site, server, card, and check records fit together.

## Picture

```text
Site [1] ------- [0..*] Server [1] ------- [0..1] Card
Server [1] ----- [0..*] Link   [0..*] ----- [1] Check
```

From a site, follow the first line to zero or more servers. Each server has one site.
A server has zero or one card. Each card belongs to one server.
Each link points to exactly one server and one check. Each server or check can have many links.

## Example

```python
links = {("web", "disk"), ("web", "cpu"), ("db", "disk")}
print(("db", "disk") in links)
print(("db", "cpu") in links)
```

```text
True
False
```

## Common mistakes

A foreign key on the many side may repeat. Add a unique rule only when the data needs it.
A foreign key alone does not require a non-null value. Use NOT NULL when the link is required.

## At work

A site field on a server helps query machines by site. A junction table helps query checks by server or servers by check.

## Summary

Read each end of the line. Use foreign keys for valid links and unique keys to limit repeated rows.
