# REST design

A phone and a desktop app both manage repair tickets. They share URLs and rules for changes.

## Resource addresses

```text
/tickets       GET list       POST create
    |
    +-- /4     GET one        PUT replace     DELETE remove
```

The collection is /tickets. The branch represents the full path /tickets/4 for one item.

## Example

```python
tickets = {4: "Door"}
for attempt in range(2):
    if 4 in tickets:
        del tickets[4]
        print(204)
    else:
        print(404)
```

The first line is 204. The second line is 404. Both requests leave the item absent.

## Common mistakes

Keep GET safe. Avoid using GET to close a ticket.
Match both the URL and the method. A client can read and create at the same collection URL.
Retries of POST may create duplicates. A lost response does not tell the client if the write happened.

## Real-world use

A mobile app may retry when its signal is weak. Use stable resource URLs.
If POST needs reliable retries, the server can store a client request key with the result and reuse it.

## Summary

Name the thing with a URL. Choose a method by its intended effect. Return a status that explains the result.
