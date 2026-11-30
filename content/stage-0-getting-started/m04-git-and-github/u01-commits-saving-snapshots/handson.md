# Home terminal lab

Use Git in a new temporary folder. The name and email settings apply only to this lab.
`git init -b main` starts a repository on a branch named main. Use Git 2.28 or later for these labs.
`-m` gives the commit message. `git show REF:path` reads the saved file at REF.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/commits-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  git init -q -b main || exit 1
  git config user.name 'Lab Learner'
  git config user.email learner@example.invalid
  printf '%s\n' draft > check.txt
  git add check.txt
  git commit -qm 'Start checklist'
  git tag first
  printf '%s\n' ready > check.txt
  git add check.txt
  printf '%s\n' hold > check.txt
  git status --porcelain=v1
  git diff --cached
  git commit -qm 'Mark ready'
  git show HEAD:check.txt
  git show first:check.txt
  printf '%s\n' 'temp.log' > .gitignore
  printf '%s\n' 'scratch' > temp.log
  git status --porcelain=v1 --ignored
  git log --oneline
)
```

The first status line is `MM check.txt`. The staged diff adds ready.
The two show commands print `ready` and `draft`. The last status lists `!! temp.log` as ignored.
The last status also lists ` M check.txt` (the `hold` edit was never staged) and `?? .gitignore` (the new file).
The last log shows `Mark ready` first and `Start checklist` second. The IDs vary.
Try adding check.txt to .gitignore and run status again. The ` M check.txt` line stays, because ignore rules do not apply to tracked files.
Check that you can name which version is in the commit, index, and working tree.
