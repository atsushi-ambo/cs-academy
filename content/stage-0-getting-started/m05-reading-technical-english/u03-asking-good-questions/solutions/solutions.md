# Answers for Asking good questions (to people and to AI)

## `redact_secrets`

Convert `secret_keys` to a set for O(1) lookup. For each line containing `=`, split once on `=`; if the stripped key is in `secret_set`, emit `f"{clean_key}=[REDACTED]"`, otherwise keep the original line.

Next practice

- Match secret keys case-insensitively (e.g. `api_key` and `API_KEY`)

## `format_bug_report`

Build the four `## <Heading>\n<body.strip()>` blocks in a list and join them with `"\n\n"`.

Next practice

- Add an optional `context` section (such as Python version and OS)
