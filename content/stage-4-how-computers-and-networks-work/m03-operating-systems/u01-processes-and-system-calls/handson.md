# At home: see a PID and an exit status

Use a terminal on macOS or Linux. Run this read-only process check.

```sh
ps -p "$$" -o pid=
```

The shell replaces `$$` with its PID. The command prints that PID with no column name.
You may see leading spaces. Your number depends on the shell process.

```sh
sh -c 'exit 7'
printf '%s\n' "$?"
```

Expect one line, `7`. The `-c` option runs the text as a command in a child shell.
Try again with `exit 0` and expect `0`.

```sh
sh -c 'exit 3'; saved=$?; true; printf '%s %s\n' "$saved" "$?"
```

Expect `3 0`. The variable saved holds the earlier status even after true runs.

- [ ] See a PID and compare it with `printf '%s\n' "$$"`.
- [ ] Print statuses 7 and 0 in separate runs.
- [ ] Explain why saving the first status keeps it available.
