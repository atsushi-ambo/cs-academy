# Home terminal lab

Use Git in a new temporary folder. A **bare repository** stores Git data without a work tree.
Here it plays the role of the remote. The lab needs no account or network access.
`git clone` makes a second local copy. The `git -C` option runs Git in the given folder.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/remote-lab.XXXXXX") || exit 1
  cd "$lab" || exit 1
  git init -q --bare -b main shared.git || exit 1
  git init -q -b main writer || exit 1
  git -C writer config user.name 'Lab Learner'
  git -C writer config user.email learner@example.invalid
  git -C writer remote add origin ../shared.git
  printf '%s\n' 'alert: open' > writer/alerts.txt
  git -C writer add alerts.txt
  git -C writer commit -qm 'Add alert'
  git -C writer push -qu origin main
  git clone -q ./shared.git reader
  printf '%s\n' 'alert: checked' > writer/alerts.txt
  git -C writer add alerts.txt
  git -C writer commit -qm 'Check alert'
  git -C writer push -q origin main
  git -C reader fetch -q origin
  git -C reader rev-list --count main..origin/main
  cat reader/alerts.txt
  git -C reader pull -q --ff-only
  git -C reader rev-list --count main..origin/main
  cat reader/alerts.txt
)
```

The four lines are `1`, `alert: open`, `0`, and `alert: checked`.
Replace reader's pull with another fetch. The final count will stay 1, and the file will stay open.
Check that you can point to the reference that moved on fetch and the branch that moved on pull.

To rehearse a PR, write `base: main`, `head: tune`, and one sentence describing a change.
If you have your own private GitHub practice repository, you can try the same flow there.
Make and push a branch with sample text. Open a draft PR with main as base and your branch as head.
Check the proposed files before asking anyone to review. The local lab covers push and pull without this step.
