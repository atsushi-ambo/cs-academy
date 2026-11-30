# Solutions

## `stream_lines`

Joining first is convenient for a bounded batch. A live server keeps a buffer between reads and caps request size.

O(n + c) time and O(n + 1) extra space for n characters across c chunks.

## `udp_replies`

The reply goes back to its own sender. Even duplicate arrivals get replies under this contract.

O(n + c) time and space for n characters in c datagrams.

## `tcp_response`

The handler receives only complete lines. Framing is a separate job and can leave an unfinished tail.

O(c) time and space for c lines, since the command text being compared and each reply are fixed-size.

## Next practice

- Two Requests in One TCP Read
- UDP Replies to Mixed Senders
