# Solutions

## `stream_pieces`

A stream ID lets a receiver send each piece to the right request while keeping its observed order.

O(n) time for n frames and O(k) space for k matching pieces.

## `tcp_visible`

The smallest missing index is where the transport must pause. The slice stops before that slot.

O(m + k) time for m lost indexes and k returned slots, and O(k) output space.

## `quic_visible`

Only the stream with a gap waits in this model. Earlier pieces of that stream were already deliverable.

With lists, time is O(n × (1 + m)) for n slots and m missing indexes. Space is O(m + k) for blocked labels and k output slots.

## Next practice

- Two Streams in One Lost Packet
- HTTP Version from a Client Report
