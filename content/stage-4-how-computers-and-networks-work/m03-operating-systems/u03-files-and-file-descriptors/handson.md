# At home: redirect streams and test a shared offset

Use a disposable working folder on macOS or Linux. These examples create files with fixed names.

```sh
sh -c 'printf "ready\n"; printf "warn\n" >&2' > output.txt
cat output.txt
```

The first command writes `warn` to the terminal. The second prints `ready` from the file.
Add `2> errors.txt` to the first command. Now the warning appears only when you read errors.txt.

Save this script as `read_fd.py` in the same folder. Run it with `python3 read_fd.py`.

```python
import os

fd = os.open("output.txt", os.O_RDONLY)
copy = os.dup(fd)
try:
    print(os.read(fd, 2).decode("ascii"))
    print(os.read(copy, 8).decode("ascii").strip())
finally:
    os.close(copy)
    os.close(fd)
```

`os.open` returns a descriptor, and `O_RDONLY` asks for read-only access.
`os.read` returns bytes. `decode` turns them into text, and `strip` removes the final newline.
The `finally` block closes both descriptors when the reads finish or raise an error.

```text
re
ady
```

Change `os.dup(fd)` to `os.open("output.txt", os.O_RDONLY)`. Now the second line prints `ready`.
Each open starts its own offset at zero.

- [ ] Observe separate destinations for normal output and warnings.
- [ ] Compare the second read when it uses dup with a read from a fresh open.
