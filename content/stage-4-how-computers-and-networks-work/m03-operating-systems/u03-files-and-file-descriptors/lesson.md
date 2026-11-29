# Files and file descriptors

## Why

A log writer opens a path once and can then write many times using an FD.
The number makes sense only in that process's descriptor table.

## Diagram

```text
process table           kernel record                  file
[3] ---------------+--> open file description ------> access.log
[5] (from dup(3)) --+    offset = 2
```

Both arrows enter the same record. If FD 5 reads one byte, the record's offset becomes 3.
Another open of the same path can have its own record and offset.

## Example

Open the ASCII text `boot` as FD 0 and duplicate it as FD 1.
(Real programs start at FD 3, because 0, 1 and 2 are already taken. The model has no reserved numbers.)
A two-byte read through FD 0 returns `bo` and moves the offset to 2.
Close FD 0. Reading up to four bytes through FD 1 returns `ot`.
The following positive-size read returns no bytes.

## Common mistakes

A path names a place in a file system. A descriptor is a number in a process.
A duplicate shares the offset. A fresh open starts with its own offset.
At EOF, advance the offset by the bytes returned, which may be zero.

## Real-world use

Shell redirection sends program output to a file while errors still appear in the terminal.
The shell sets up the standard descriptors before the program starts.

## Summary

A descriptor points to an open file description. The record carries the current offset.
Closing one descriptor removes one link. The lowest free number can be reused.
