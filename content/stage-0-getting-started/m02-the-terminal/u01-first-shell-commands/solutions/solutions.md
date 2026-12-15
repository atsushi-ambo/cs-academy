# Answers for Your first shell commands (pwd, ls, cd, mkdir)

## `change_dir`

Resolve empty or `~` targets to `home`, keep absolute targets as-is, and join relative targets onto `cwd`. Then normalize `.` and `..` using a list stack. Time and extra space are O(n) for n characters.

Next practice

- Handle `cd -` by keeping track of `prev_cwd`

## `make_dir`

Build the full target path from `cwd` and `name`. Return `None` if it already exists in `dirs`; otherwise copy `dirs`, add the new path, and return `sorted(updated)`.

Next practice

- Add a `parents=True` option like `mkdir -p`
