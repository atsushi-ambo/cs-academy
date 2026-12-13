# Your first shell commands (pwd, ls, cd, mkdir)

## Why
Every developer uses the terminal to move around projects, inspect files, and create folders quickly without clicking through menus.

## Map
```text
pwd         -> print working directory (/home/user/app)
ls          -> list files (add -a to see hidden dotfiles)
cd <dir>    -> change working directory (cd ~ goes home, cd .. goes up)
mkdir <dir> -> create a new directory
```

## Example
```sh
pwd
mkdir notes
cd notes
pwd
```
If you start in `/home/user`, the second `pwd` prints `/home/user/notes`.

## Common mistake
Forgetting that `ls` hides files starting with `.` (such as `.git` or `.env`) unless you pass `-a`.

## At work
When a script fails with `No such file or directory`, run `pwd` and `ls` first to confirm where you are and what files exist.

## Summary
Use `pwd` to see where you are, `ls` to look around, `cd` to move, and `mkdir` to make a new folder.
