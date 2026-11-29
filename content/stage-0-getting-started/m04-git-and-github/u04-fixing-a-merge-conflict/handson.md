# Home terminal lab

Use Git in a new temporary folder. This lab creates a conflict on one line.
`git -c key=value` sets an option for just that command.
This merge uses the usual marker style described in the step "Read the signs that Git leaves".

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/conflict-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  git init -q -b main || exit 1
  git config user.name 'Lab Learner'
  git config user.email learner@example.invalid
  printf '%s\n' 'limit=20' > limits.txt
  git add limits.txt
  git commit -qm 'Set the starting limit'
  git switch -qc tune
  printf '%s\n' 'limit=45' > limits.txt
  git add limits.txt
  git commit -qm 'Tune for a spike'
  git switch -q main
  printf '%s\n' 'limit=30' > limits.txt
  git add limits.txt
  git commit -qm 'Tune for normal load'
  git -c merge.conflictStyle=merge merge --no-edit tune
  git status --porcelain=v1
  cat limits.txt
  printf '%s\n' 'limit=35' > limits.txt
  git status --porcelain=v1
  test "$(cat limits.txt)" = 'limit=35' || exit 1
  git add limits.txt
  git diff --cached --check || exit 1
  git commit -qm 'Agree on a limit'
  git show HEAD:limits.txt
  git show -s --format=%P HEAD
)
```

The merge stops and the first status prints `UU limits.txt`.
The file shows `<<<<<<< HEAD`, then limit=30, a separator, limit=45, and `>>>>>>> tune`.
The edit picks 35 as a sample decision for this lab. A real service needs its own tests and a reason.
The second status still prints `UU limits.txt`. Only staging records the choice.
The first show command prints `limit=35`. The last line has two parent IDs, which vary.
As a second run, try `git merge --abort` right after the first status and stop there.
Check that you can tell the difference between editing the file and recording the resolution.
