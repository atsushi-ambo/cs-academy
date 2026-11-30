# Solutions

## `transfer_paths`

Stripping trailing slashes also handles / as a base. The new paths use O(n) time and space for n total characters in the two results and directory inputs.

## `matches_digest`

The digest covers every byte. Hashing n bytes takes O(n) time and O(1) extra space beyond the input.

## `publish_status`

First require an actual copy, then check its contents and final name. Three boolean checks take O(1) time and space.

## Next practice

- Transfer Direction Trace
- Verify the Daily Report
