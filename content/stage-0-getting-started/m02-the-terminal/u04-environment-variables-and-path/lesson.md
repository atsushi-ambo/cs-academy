# Environment variables and PATH

## Why
When your terminal says `command not found`, or runs the wrong version of Python, the cause is almost always `PATH` or another environment variable.

## Map
```text
PATH="/usr/local/bin:/usr/bin:/bin"
  1. Check /usr/local/bin/python3  -> found! Stop and run this one.
  2. (never reached) /usr/bin/python3
```

## Example
```sh
export APP_ENV=staging
echo "$APP_ENV"
which python3
```
`export` shares `APP_ENV` with child processes. `which python3` shows the first matching executable found in `PATH`.

## Common mistake
Writing `PATH="/my/bin"` instead of `PATH="/my/bin:$PATH"`. Overwriting `PATH` without `$PATH` hides basic commands like `ls` and `cat`.

## At work
Apps read secrets and settings (such as `DATABASE_URL` or `PORT`) from environment variables instead of hard-coding them into source code.

## Summary
Environment variables pass settings to processes. `PATH` is a colon-separated list of folders searched from left to right; the first match wins.
