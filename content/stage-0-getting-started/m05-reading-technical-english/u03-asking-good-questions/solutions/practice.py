def redact_secrets(text, secret_keys):
    """
    Replace values of sensitive KEY=VALUE lines with '[REDACTED]'.
        secret_keys is a set or list of key names (e.g. {"API_KEY", "PASSWORD"}).
        For each line in text: if it contains '=' and the stripped key before the
        first '=' is in secret_keys, replace the line with f"{key}=[REDACTED]".
        Keep all other lines unchanged. Return the joined lines with '\\n'.
        Example: redact_secrets("PORT=80\\nAPI_KEY=xyz", {"API_KEY"})
        returns "PORT=80\\nAPI_KEY=[REDACTED]".
    """
    secret_set = set(secret_keys)
    result = []
    for line in text.splitlines():
        if "=" in line:
            key, _ = line.split("=", 1)
            clean_key = key.strip()
            if clean_key in secret_set:
                result.append(f"{clean_key}=[REDACTED]")
                continue
        result.append(line)
    return "\n".join(result)


def format_bug_report(goal, repro, expected, actual):
    """
    Format a four-part Markdown bug report with stripped text in each section.
        Return a single string with sections in this exact order:
        "## Goal\\n<goal>\\n\\n## Repro\\n<repro>\\n\\n## Expected\\n<expected>\\n\\n## Actual\\n<actual>"
        Strip leading and trailing whitespace from each argument.
    """
    sections = [
        f"## Goal\n{goal.strip()}",
        f"## Repro\n{repro.strip()}",
        f"## Expected\n{expected.strip()}",
        f"## Actual\n{actual.strip()}",
    ]
    return "\n\n".join(sections)
