# Solutions

## `quorum_read`

Rejecting an empty response list avoids returning a bogus value when no replicas responded.
`max(responses, key=lambda item: item[0])` finds the tuple with the largest version and preserves the first item on a tie.
With `r` responses, time is O(r) and extra space is O(1).

## `lamport_receive`

Taking `max(local_clock, received_clock) + 1` ensures the local clock strictly exceeds both its previous value and the sender's timestamp.
Time and extra space are both O(1).

## `election_winner`

Counting votes in a dictionary and returning as soon as a candidate reaches `total_nodes // 2 + 1` finds the unique majority winner.
With `v` votes and `c` distinct candidates, time is O(v) and extra space is O(c).

## Next practice

- Simulate a 5-node cluster where 2 nodes crash and verify reads/writes still succeed with R=3, W=3
- Track causal chains across 3 nodes using Lamport clocks
- Extend `election_winner` to ignore duplicate votes from the same voter ID
