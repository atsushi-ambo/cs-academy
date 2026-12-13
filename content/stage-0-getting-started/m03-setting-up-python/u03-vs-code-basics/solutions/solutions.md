# Answers for VS Code basics: open, edit, run, debug

## `merge_settings`

Copy `user_settings` into a new dictionary with `dict(user_settings)`, then call `merged.update(workspace_settings)` so workspace values override user values without mutating either input.

Next practice

- Add a third `default_settings` layer underneath `user_settings`

## `trace_until_breakpoint`

Loop with `enumerate(lines, start=1)` so line numbers match editor line numbers. Break as soon as `line_no == breakpoint_line` before executing that line, then return `state`.

Next practice

- Support a set of multiple breakpoints and return `(paused_line, state)`
