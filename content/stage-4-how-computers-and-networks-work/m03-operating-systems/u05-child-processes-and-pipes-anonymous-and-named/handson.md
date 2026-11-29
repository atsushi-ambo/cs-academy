# At home: wire a pipeline and a named FIFO

Run on macOS or Linux. Print two words but only one newline.

```sh
printf 'api\ndb' | wc -l | tr -d '[:blank:]'
```

Expect `1`. The last command removes any spaces or tabs before the count.
Add a final newline inside the quotes and expect `2`.

Now create a FIFO in a new temporary folder. Run the commands in one shell.

```sh
dir=$(mktemp -d) && mkfifo "$dir/inbox"
```

Run the next block only if the FIFO was created. `&` starts the writer in the background.
`$!` is its PID. `wait` collects the background writer's exit status.

```sh
printf 'up\n' > "$dir/inbox" &
writer=$!
cat "$dir/inbox"
wait "$writer"
printf '%s\n' "$?"
```

Expect `up` on the first line and `0` on the next.
Try it again with `printf 'down\n'` in the writer. Expect `down` followed by `0`.
When done, remove just the FIFO and its empty practice folder with `rm "$dir/inbox"` and `rmdir "$dir"`.

- [ ] See the line count change with the last newline.
- [ ] Watch the FIFO reader print the line and leave after the writer closes.
- [ ] Read the writer's exit status after wait.
