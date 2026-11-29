# Unix domain sockets and RPC

## Why

A local queue service can serve many tools on the same machine.
A tool asks for a value while the service owns and updates the queue.
A Unix domain socket path lets the tool connect to the service.

## Diagram

```text
client -- connect to path --> listener -- accept --> server connection
client <===== JSON request and reply on the connected stream =====> server connection
```

The first arrow shows how the client finds the server. Accept opens a new endpoint for this client.
The second line shows bytes moving in either direction on the connection.

## Example

A client sends a JSON line with ID 7 and method ping.
The server dispatches ping and returns a JSON line with ID 7 and result pong.
If two lines arrive in one read, split them at the newline delimiters.
If the last line is incomplete, keep that tail for the next read.

## Common mistakes

A socket path names an endpoint; it does not store the conversation.
A read can end at any byte. Use the agreed frame delimiter.
If replies arrive out of order, match each one by ID instead of by position.

## Real-world use

A command-line client can ask a local worker service for its queue status.
The local socket carries bytes. The RPC protocol gives the bytes a meaning.

## Summary

Bind, listen, connect, and accept set up a local connection.
Framing finds messages in the byte stream. Dispatch selects a method, and IDs match replies.

### Model explanation

I keep the unfinished bytes and add the next chunk. Each newline ends a complete JSON reply. I read each reply's ID and use it to find the pending call.
