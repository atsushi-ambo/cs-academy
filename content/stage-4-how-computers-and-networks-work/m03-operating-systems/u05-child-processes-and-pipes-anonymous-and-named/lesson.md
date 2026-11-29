# Child processes and pipes (anonymous and named)

## Why

A log tool can run a helper and pass it bytes as they arrive.
The parent can collect the helper's exit status after the work ends.

## Diagram

```text
parent shell -- starts --> producer
    |
    +------- starts -----> consumer

producer stdout --> [kernel pipe buffer] --> consumer stdin
```

The shell starts both processes and connects two pipe ends.
The producer writes to one end. The consumer reads from the other.

## Example

Two writers hold open the same pipe. One writes `ok` and closes.
A read can get `ok`. The next read waits because one writer is still open.
After the last writer closes, the empty pipe returns EOF.

## Common mistakes

Fork gives a child a new PID. Exec loads a new program in the same process.
A pipe carries a byte stream. It does not group bytes into messages.
End of data for now is not EOF while any writer is still open.

## Real-world use

A pipeline can send log lines from a generator to a counter.
A named FIFO lets a log reader and a writer open the same path in separate commands.

## Summary

Wait collects a child's status. A pipe sends bytes to a reader in order.
An anonymous pipe has no path. A named FIFO has a path.
EOF needs an empty buffer and no open write ends.

### Model explanation

The buffer is empty, but an open writer can still send bytes. The reader waits for data or for that writer to close. When the last writer closes and no bytes remain, the reader sees EOF.
