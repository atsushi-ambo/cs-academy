# Answers for Branches and merges

## `is_ancestor`

Each reached commit has at most two parents. With dictionary lookup, the walk takes O(k) time and extra space for k reachable commits.

Next practice

- List all commits reachable from a tip

## `merge_kind`

The direction of ancestry decides the result. The two membership checks cost O(n + m) time for the list lengths and O(1) extra space.

Next practice

- Draw a graph that needs a three-way merge

## `record_merge`

The merge record links both histories. The two shallow copies take O(c + b) time and extra space for c commits and b branch names.

Next practice

- Trace the parent order when merging into a different branch
