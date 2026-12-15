# Solutions

## `parse_instructions`

Strip whitespace, skip blank lines and `#` comments, and split once on whitespace (`split(None, 1)`) so arguments keep internal spaces intact. Time is O(n) in the number of lines.

## `check_cache_order`

Locate the first dependency `COPY` and the first full-source `COPY`, then verify a `RUN` step (such as `pip install`) sits between them so source edits do not invalidate dependency installation.

## `lint_dockerfile`

Parse the instructions in a single pass and check for unpinned `FROM` tags, missing `WORKDIR`, and shell-form `CMD`, returning issue codes in deterministic order.
