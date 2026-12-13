# Answers for Reading and moving files (cat, less, cp, mv, rm)

## `move_file`

First check whether `src` exists in `files`. Make a shallow copy with `dict(files)`, pop `src` to get its content and remove the old key, then assign `updated[dst] = content`. This handles both renaming and `src == dst`.

Next practice

- Refuse to overwrite `dst` when `no_clobber=True` (like `mv -n`)

## `page_lines`

Convert the 1-based page number to a 0-based start index with `(page - 1) * page_size`, then slice `lines[start : start + page_size]`. Slicing past the end safely returns an empty list.

Next practice

- Compute the total number of pages for a given list of lines
