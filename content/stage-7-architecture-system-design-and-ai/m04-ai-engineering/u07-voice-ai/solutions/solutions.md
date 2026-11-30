# Solutions

## `join_chunks`

Checking the count catches even a missing last chunk. Checking the index catches gaps and repeats.
With k chunks holding b bytes, this takes O(k + b) time and O(k + b) space including the joined bytes.

## `transcribe_clip`

A fixed dictionary lets a test choose exactly what the next stage receives.
For b bytes, hashing a new key costs O(b) time. Dictionary lookup after that is O(1) on average.
The function returns a stored string without copying it, so extra space is O(1).

## `voice_times`

The first number captures the wait for the user. The second adds the playback itself.
For fixed-size timing values, this is O(1) time and space.

## `voice_turn`

Each result shows how far the turn got. The app keeps the written reply if audio generation fails.
For n transcript characters and r reply characters, the glue code uses O(n + r) time and space.
This excludes work and audio held inside the three stage functions.

## Next practice

- Keep the best transcript after a retry
- Measure time to first sound
- Show text after a speaker error
