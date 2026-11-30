# HTTP/2 and HTTP/3: what changed

## Why

A small response can wait behind a large one. The delivery order depends on the HTTP version and its transport.

## Diagram

```text
Send order     image A   menu B   image C
Lost           image A
HTTP/2 TCP     [ gap  -> waits  -> waits ]
HTTP/3 image   [ gap  ------------ waits ]
HTTP/3 menu              ready
```

TCP cannot pass later bytes to HTTP/2 before the gap closes.
QUIC can deliver menu B while waiting for image A, as long as the menu data arrived.

## Example

```python
frames = [("image", "A"), ("menu", "B"), ("image", "C")]
blocked = ["image"]
for stream, piece in frames:
    if stream not in blocked:
        print(piece)
```

Expected output is `B`. Here the image stream already has a gap and the menu has none.

## Common mistakes

HTTP/2 multiplexes requests but still shares one ordered TCP stream.
HTTP/3 uses UDP underneath QUIC. QUIC manages lost data and keeps order within each stream.
It cannot defeat all bottlenecks. A lost packet may carry data from several streams.

## At work

Read the version the client used. Some clients and networks cannot use QUIC, so a client may fall back.
A service can advertise an HTTP/3 endpoint with an `Alt-Svc` header.
Clients and servers choose an application protocol with **ALPN** during TLS.

## Summary

HTTP methods and statuses keep their meaning. The versions change how requests and replies travel.
HTTP/2 multiplexes over TCP. HTTP/3 uses QUIC streams to limit the effect of an ordered delivery gap.

## Unit checkpoint

The first menu piece is missing, and two image pieces follow it. Draw what is visible in HTTP/2 and HTTP/3. Explain the different outcomes.

## English model answer

HTTP/2 uses one TCP byte stream, so a gap can hold up both responses. QUIC keeps order within each stream. The menu can keep going if its own data is ready.
