# Home terminal lab

Practice `pwd`, `mkdir`, `cd`, and `ls -a` in a safe temporary directory.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/shell-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  pwd
  mkdir project
  cd project || exit 1
  touch readme.txt .env
  ls
  ls -a
  cd .. && pwd
)
```

- `ls` shows `readme.txt` only.
- `ls -a` shows `.`, `..`, `.env`, and `readme.txt`.
- `cd ..` moves back up to the parent folder.

Check that `ls -a` reveals `.env` while plain `ls` hides it, and that the final `pwd` matches the first `pwd`.
