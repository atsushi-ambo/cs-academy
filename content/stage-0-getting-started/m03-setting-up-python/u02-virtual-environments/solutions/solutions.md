# Answers for Virtual environments: why and how

## `parse_pyvenv_cfg`

Split the file into lines, skip blank lines or lines without `=`, split once on `"="`, and strip both key and value.

Next practice

- Convert `"true"` / `"false"` values into Python booleans

## `find_conflicts`

Check every package in `env_a`: if it also exists in `env_b` with a different version string, add it to the list and return the sorted result.

Next practice

- Return a dictionary mapping each conflicting package to `(version_a, version_b)`
