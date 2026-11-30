# Home terminal lab

Use a macOS or Linux terminal. The commands write only in a new temporary folder.
`printf '%s\n'` writes each given value on its own line.
`cat` shows file text. Braces group commands for a shared redirect.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/pipes-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  printf '%s\n' 'OK boot' 'WARN west' 'WARN east' > server.log
  grep WARN < server.log | wc -l > count.txt
  cat count.txt
  printf '%s\n' ready > report
  printf '%s\n' busy > report
  cat report
  printf '%s\n' idle >> report
  cat report
  { printf '%s\n' sample; printf '%s\n' alert >&2; } 2> errors.txt | cat
  cat errors.txt
)
```

Expect `2` (spaces before it are fine), then `busy`, then `busy` and `idle`.
The pipe prints `sample`. The last cat prints `alert` from errors.txt.
Run again with `grep OK` to see the count fall to 1.
Check that you can explain which use of `>` replaced a file.
