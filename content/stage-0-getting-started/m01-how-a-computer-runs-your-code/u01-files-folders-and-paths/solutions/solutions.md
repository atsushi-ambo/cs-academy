# Answers for Files, folders, and paths

## `anchor_path`

Absolute text keeps its own root. Relative text needs a starting folder. Joining takes O(n) time and extra space for n result characters.

Next practice

- Build a relative path from a project folder

## `normalize_path`

The list holds the folder names from root to the current point. Each piece is handled once. Splitting and joining take O(n) time and extra space for n characters.

Next practice

- Trace a path that goes up and down twice

## `open_from`

The lookup uses the chosen folder to tell identical names apart. Building and hashing the key takes O(n) time and extra space for n characters. Lookup is O(1) on average in the number of files.

Next practice

- Open a known file by its full path
