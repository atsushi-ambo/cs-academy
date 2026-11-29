# Commits: saving snapshots

## Why
A saved version lets you compare a new checklist with the one you used before.

## Flow
```text
working tree -- git add --> index -- git commit --> commit B
                                                      |
                                                   parent
                                                      v
                                                   commit A <-- tag
```
Git stages text and saves the index. B points to A. The tag keeps pointing to A.

## Example
```python
index = {"check.txt": "draft"}
saved = index.copy()
index["check.txt"] = "ready"
print(saved["check.txt"])
```
This prints `draft`. Updating the index leaves the saved map alone.

## Common mistake
An edit after git add stays in the working tree. Run status and check the staged diff before committing.
Ignore rules apply to untracked paths. They do not remove tracked files from history.

## At work
Commit a checklist with a message about the change. Tag a commit when the team ships that version.

## Summary
The index holds the next snapshot. A commit saves it with a message and a parent link.

## Model answer

Git stages the file text when I run git add. The commit saves that staged text. The later edit remains in my working tree until I stage it.
