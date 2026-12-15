# Reading and moving files (cat, less, cp, mv, rm)

## Why
Every day you inspect logs, copy config templates, rename scripts, and clean up temporary files in the terminal.

## Map
```text
cat file.txt         -> print the entire file to the terminal
less file.txt        -> read one page at a time (Space = next, q = quit)
cp src dst           -> copy src to dst (src stays)
mv src dst           -> move or rename src to dst (src is gone)
rm file.txt          -> permanently delete file.txt (no Trash!)
```

## Example
```sh
cp config.example.yaml config.yaml
mv draft.txt report.txt
```
`cp` leaves `config.example.yaml` untouched. `mv` renames `draft.txt` to `report.txt`.

## Common mistake
`rm` does **not** send files to the Trash or Recycle Bin. Once deleted with `rm`, a file is gone immediately.

## At work
Use `less` instead of `cat` on large log files so you do not flood your terminal screen with thousands of lines.

## Summary
Use `cat` for short files, `less` for long files, `cp` to duplicate, `mv` to move or rename, and `rm` with care.
