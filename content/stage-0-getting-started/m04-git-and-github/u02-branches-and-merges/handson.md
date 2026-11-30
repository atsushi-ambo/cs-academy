# Home terminal lab

Use Git in a new temporary folder. First, make one branch longer than main.
Then add a different file on each branch so they split.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/branches-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  git init -q -b main || exit 1
  git config user.name 'Lab Learner'
  git config user.email learner@example.invalid
  printf '%s\n' baseline > service.txt
  git add service.txt
  git commit -qm 'Start service notes'
  git switch -qc tune
  printf '%s\n' tune > service.txt
  git add service.txt
  git commit -qm 'Tune service notes'
  git switch -q main
  git merge --ff-only tune
  git rev-list --count HEAD
  printf '%s\n' ops > owner.txt
  git add owner.txt
  git commit -qm 'Name owner'
  git switch -q tune
  printf '%s\n' checks > tests.txt
  git add tests.txt
  git commit -qm 'List checks'
  git switch -q main
  git merge --ff-only tune || printf '%s\n' 'History split'
  git merge --no-edit tune
  git rev-list --count HEAD
  git show -s --format=%P HEAD
)
```

The first count is `2`. No merge commit was added.
The second ff-only command stops. The script prints `History split`.
The regular merge succeeds because the edits touch different files. It keeps the default message.
The final count is `5`. The final output line has two parent IDs, which vary.
Before merging, try `git log --oneline --graph --all` to see both paths.
Check that you can tell which tips lead back to the starting commit.
