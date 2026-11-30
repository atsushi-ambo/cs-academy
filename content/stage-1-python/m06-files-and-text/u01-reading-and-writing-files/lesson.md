# Reading and writing files, with

## Why files matter

A server can save a status report for the next shift. A log can grow too big to read all at once.

## From path to text

```text
folder / name -> open path -> read or write -> close
draft path    -> write and close -> replace target path
```

Text description. A path points to a file. A with block keeps the file open for the work.
For a safe update, finish and close the draft before moving it over the target.

## Example

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    path = Path(folder) / "shift.txt"
    with path.open("w", encoding="utf-8", newline="\n") as file:
        file.write("夜\n")
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write("朝\n")
    print(repr(path.read_text(encoding="utf-8")))
```

Expected output

```text
'夜\n朝\n'
```

## Common mistakes

Mode w clears old data. Use mode a to add to the end.
Write your own newline when using write.
The newline setting controls how those newlines are stored.
Use a file loop for a big log so you keep only the current line.

## At work

Count alerts by scanning a log. Publish a new report by closing a temporary file and moving it over the old one.
The published file keeps the draft's permissions. To make a private report, set those permissions when creating the draft.

## Summary

Choose the mode first. Use UTF-8 and with. Replace a report only after its new file is complete.
