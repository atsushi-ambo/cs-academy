# Layers: from Ethernet to HTTP

## Why

A page can fail at several points. If you know which layer speaks, you know which check to make next.

## Diagram

```text
Ethernet frame [ IP packet [ TCP segment [ HTTP bytes ] ] ]
client    -- frame 1 -->  router  -- frame 2 -->  server
```

Each wrapper carries the one inside it. The router makes a new frame for frame 2.
The IP destination still names the server in this example.

## Example

```python
data = "GET"
for label in ["TCP", "IP", "Ethernet"]:
    data = (label, data)
print(data[0])
```

Expected output is `Ethernet`. This is the outside label. Real TCP can split one HTTP message across segments.

## Common mistakes

A next-hop MAC address is only for one link. You can see an HTTP error after TCP has worked.

## At work

If curl prints a 404 status, check the request path and the service or proxy that answered.
If it cannot connect, check reachability and the service port.

## Summary

HTTP gives the bytes meaning. TCP carries ordered bytes. IP crosses networks. Ethernet covers one link at a time.

## Unit checkpoint

A proxy returns HTTP 503. Trace the reply through the four layers. Name the first log you would read to learn why the proxy replied.

## English model answer

The proxy makes an HTTP reply with status 503. TCP carries the reply as ordered bytes. IP routes the packets back to the client. Ethernet frames carry them on each Ethernet link. The client reads them in reverse layer order. I would first check the proxy's error log at the time of the request for clues about the upstream service.
