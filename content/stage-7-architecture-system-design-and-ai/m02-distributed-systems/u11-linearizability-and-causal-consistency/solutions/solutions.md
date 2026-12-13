# Solutions

## `vc_happens_before`

Taking the union of keys handles omitted zero entries cleanly. Requiring every entry `<=` and at least one `<` distinguishes strict causal precedence from equality and concurrency.
For `N` nodes, time is O(N) and space is O(N).

## `deliver_causal`

Copying `local_vc` and `buffer` preserves immutability. Repeatedly scanning `pending` delivers any message whose sender counter is `vc[sender] + 1` and whose other entries are `<= vc[k]`, unlocking dependent messages on subsequent passes.
With `m` buffered messages and `N` nodes, worst-case time is O(m^2 * N) and space is O(m + N).

## `deliver_total_order`

Indexing messages with `seq >= next_seq` into a `pending` dictionary (using `setdefault` so the first payload wins on duplicates) lets the `while next_seq in pending` loop drain all contiguous messages in O(m) time and O(m) space.

## Next practice

- Implement vector clock merge (`vc_merge`) for multi-leader conflict detection
- Check whether a short single-register read/write history is linearizable
- Add a leader sequencer that assigns strictly increasing sequence numbers for total order broadcast
