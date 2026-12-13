# Answers for Environment variables and PATH

## `parse_env_lines`

Iterate over `text.splitlines()`, strip whitespace, and skip blank lines or comments. Use `line.split("=", 1)` so an `=` inside a token or URL stays in the value.

Next practice

- Strip matching surrounding quotes from values

## `resolve_command`

Split `path_value` on `":"` and check each non-empty directory in order. Returning on the first hit models how earlier `PATH` directories shadow later ones.

Next practice

- Return all matching executables in `PATH` order (like `which -a`)
