# Fixing a merge conflict

## Why
Two changes can ask for different settings in the same place. The team needs to decide what the service should use.

## Compare
```text
         base: limit=20
           /          \
current: limit=30    incoming: limit=45
           \          /
         choose and test
```
Both sides change the base. The last line is a step for the person doing the merge.

## Example
```python
base = "limit=20"
current = "limit=30"
incoming = "limit=45"
print(current != base and incoming != base and current != incoming)
```
This prints `True`. The one-setting model sees a conflict.

## Common mistake
Removing markers makes the file easier to read. Git also needs you to stage the chosen result.
A file can delete a setting, change it, or leave it alone. Check what each side meant to do.

## At work
Ask the other editor why the setting changed. Test that the final choice works before you finish the merge.

## Summary
Read all three versions. Decide on one result and test it. Stage each choice before committing.

## Model answer

The base shows what each side changed. I choose safe final text, remove the markers, and test the file. I stage the result with git add and check status before I commit.
