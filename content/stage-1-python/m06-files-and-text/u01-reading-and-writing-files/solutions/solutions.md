# Solutions

## Read a note as UTF-8 (`read_note`)

Open the supplied path in read mode. The with block closes the file even after a return. Reading n characters takes O(n) time and O(n) memory for the text.

## Count log entries with a prefix (`count_prefix`)

Read each line once and count only its first characters when checking the prefix. For n characters and longest line of length L, time is O(n) and extra memory is O(L), plus a bounded file buffer.

## Publish a complete report (`replace_report`)

The temporary folder keeps the draft beside the target file. Create the draft with owner-only permissions on POSIX. Replacement moves the draft with those permissions. A failed write leaves the target alone and the folder is cleaned up. For n characters the write uses O(n) time, O(n) extra memory for encoding, and O(n) temporary disk space.

## Next practice

LeetCode Explore — Arrays 101.
