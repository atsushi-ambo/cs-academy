# Home terminal lab

Practice `cat`, `cp`, `mv`, and `rm` inside a safe temporary folder.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/files-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  printf 'line 1\nline 2\n' > notes.txt
  cp notes.txt backup.txt
  mv notes.txt final.txt
  cat final.txt
  ls
  rm backup.txt
  ls
)
```

- `cp` creates `backup.txt` while keeping `notes.txt`.
- `mv` renames `notes.txt` to `final.txt`.
- `rm backup.txt` deletes `backup.txt` immediately.

Check that the first `ls` shows `backup.txt` and `final.txt`, and the second `ls` shows only `final.txt`.
