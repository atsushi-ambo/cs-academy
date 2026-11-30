# TCP vs UDP: write a socket server

## Why

A request may be split across TCP reads. A server must read until the application rule says the request is ready.

## Diagram

```text
TCP reads:   ["st"] ["atus\n"] -> buffer -> one line "status"
UDP reads:   ["st"] ["atus"]   -> two datagrams
```

The TCP reads can form one line because the app looks for a newline.
The UDP example keeps the boundaries of two separate sends.

## Example

```python
parts = "".join(["pi", "ng\nsta"]).split("\n")
print(parts[:-1])
print(parts[-1])
```

Expected output is `['ping']` on the first line and `sta` on the second.

## Common mistakes

One call to TCP `recv` may return less than your read size. It can also contain several complete requests.
Empty TCP bytes signal end-of-stream. An empty UDP datagram can be valid.

## At work

Cap line length and give network calls a timeout. Log incomplete requests separately from unknown complete commands.
For a live UDP server, inspect both the message and the sender address.

## Summary

TCP offers a stream, so the application defines its message boundaries.
UDP sends datagrams, so the application must decide how to handle missing or duplicate arrivals.

## Unit checkpoint

A TCP read ends with one full line and half of the next. Predict the reply and the buffer. Compare that with two separate UDP datagrams.

## English model answer

TCP can give me only part of a line, so I keep it in a buffer until I see a newline. UDP receives one datagram at a time. I reply to the address returned with that datagram.
