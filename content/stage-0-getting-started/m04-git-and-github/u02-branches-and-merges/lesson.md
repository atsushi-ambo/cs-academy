# Branches and merges

## Why
A branch gives one change its own line of work. A merge brings changes together.

## Graph
```text
        B (old main)
       /           A   M (new main)
       \ /
        C (tune)
```
Read the graph from right to left to follow parents. M links to B and C. Both link to A.

## Example
```python
parents = {"M": ["B", "C"]}
print(parents["M"][0], parents["M"][1])
```
This prints `B C`. B is the old tip of the branch that received the merge.

## Common mistake
Creating tune gives the current commit another name. Switch to tune before committing there.
A fast-forward can move a branch without creating a merge commit.

## At work
Use separate branches for a service setting change and a guide update. Review their histories before merging.

## Summary
Check ancestry first. Move the current branch for a fast-forward. Compare three snapshots after a split.

## Model answer

Main can fast-forward when its tip is an older ancestor of tune. Git moves main to tune's tip. If both branches have new work, a clean three-way merge can save a new commit with both tips as parents.
