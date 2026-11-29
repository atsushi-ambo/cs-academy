# Files, folders, and paths

## Why
Two jobs can both write a file named `state.txt`. The path tells you which job wrote the file.

## Map
```text
/
+-- team
    +-- logs
    +-- alerts.txt
```
The root contains the team folder. Inside team, logs and alerts.txt share a parent.

## Example
```python
folder = "/team"
print(folder + "/alerts.txt")
```
This prints `/team/alerts.txt`. From `/team/logs`, the relative path `../alerts.txt` points there.

## Common mistake
A slash in the middle separates names. Only a slash at the start makes a Unix path absolute.
Our model can clean text. Real lookup can follow links and check access.

## At work
When a job runs from a new working directory, a relative log path can point to a new file.

## Summary
Find the start first. Follow each part in order. Ask for the parent when you see `..`.

## Model answer

The relative path starts at /team/logs. The two dots move up to /team, so the path points to /team/alerts.txt. With a leading slash, the lookup starts at the root.
