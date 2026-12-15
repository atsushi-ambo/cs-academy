# VS Code basics: open, edit, run, debug

## Why
A code editor with a built-in debugger lets you pause a program on any line, inspect every variable, and find bugs much faster than guessing.

## Map
```text
Open folder (workspace) -> Select .venv interpreter -> Set breakpoint -> Debug (F5)
                                                              |
                                         Pause BEFORE the highlighted line runs
                                         Step Over (F10) / Step Into (F11) / Continue (F5)
```

## Example
```text
1: total = 10
2: total = total + 5   <-- breakpoint here: total is STILL 10 when paused!
3: print(total)
```
When VS Code pauses on line 2, line 1 has finished, and line 2 has **not** executed yet.

## Common mistake
Opening a single `.py` file instead of the project folder. Always open the project folder so VS Code finds `.venv`, `.vscode/settings.json`, and relative paths correctly.

## At work
Workspace settings (`.vscode/settings.json`) override your personal User settings so everyone on the team formats and runs tests the same way.

## Summary
Open the project folder, pick the `.venv` interpreter, use breakpoints to pause before a line runs, and step through code to inspect variables.
