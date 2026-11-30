# Numbers and arithmetic solutions

## `bytes_to_mib`

A MiB contains 2 raised to the power 20 bytes. Use true division to keep fractions. For these inputs, time and extra space are O(1).

## `block_position`

The floor quotient labels the block. The remainder counts bytes from its start. A positive block size keeps that remainder within the block. Time and extra space are O(1) here.

## `combined_mib`

The sum is exact in bytes. Convert and round once so rounding errors from separate buffers cannot add up. Time and extra space are O(1) for these bounded counts.

## Next practice

LeetCode Explore: Math.
