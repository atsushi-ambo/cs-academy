# Home terminal lab

Collect environment context (OS and Python version) and practice redacting a secret before sharing a config snippet.

```sh
(
  lab=$(mktemp -d "${TMPDIR:-/tmp}/ask-lab.XXXXXX") || exit 1
  printf 'PORT=8080\nAPI_KEY=placeholder\n' > "$lab/.env"
  python3 --version
  sed 's/^API_KEY=.*/API_KEY=[REDACTED]/' "$lab/.env"
)
```

- `python3 --version` gives exact version context.
- `sed` replaces the secret value with `[REDACTED]` before you copy and paste.

Check that `PORT=8080` stays visible while `API_KEY` prints `API_KEY=[REDACTED]`.
