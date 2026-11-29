# Hands-on

Save this example as `tally.py` in a scratch directory.

```python
import sys

def main(argv, stdin, stdout, stderr):
    if len(argv) != 1:
        print("usage: tally PREFIX", file=stderr)
        return 2

    count = 0
    for line in stdin:
        if line.startswith(argv[0]):
            count += 1
    print(count, file=stdout)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin, sys.stdout, sys.stderr))
```

Run these commands in zsh or bash.

```sh
printf 'ERR disk\nINFO ok\nERR fan\n' | python3 tally.py 'ERR '
echo $?
```

Expected output

```text
2
0
```

Run `python3 tally.py` with no arguments. It prints `usage: tally PREFIX` to stderr. Next run `echo $?` to see `2`.
Change `file=stderr` to `file=stdout`. Run `python3 tally.py > result.txt`.
The usage message is now in `result.txt`. Restore `file=stderr` and run again. The file is now empty.

- [ ] I passed a prefix with a trailing space as one argument.
- [ ] I found the result, usage, and exit code in the right places.
- [ ] If I keep the script in my practice repo, I can commit it as a record of the experiment.
