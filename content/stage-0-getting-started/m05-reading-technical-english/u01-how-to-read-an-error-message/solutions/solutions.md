# Answers for How to read an error message

## `parse_error_summary`

Filter out empty lines and take `lines[-1]`. Split once on `":"` so any colon inside the error message itself stays intact, then strip both parts.

Next practice

- Handle a `SyntaxError` where the last line may contain extra details

## `find_user_frame`

Scan lines starting with `File "`. Extract the quoted path and integer line number, and overwrite `found` whenever `path.startswith(project_prefix)` so the last (innermost) user frame is returned.

Next practice

- Also extract and return the function name after `, in `
