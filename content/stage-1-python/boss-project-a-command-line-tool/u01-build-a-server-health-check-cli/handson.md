# Hands-on

Use your own terminal and synthetic data. Start in a new scratch folder.

```sh
scratch_dir=$(mktemp -d) &&
  cd "$scratch_dir" &&
  git init --quiet &&
  pwd
```

Continue only after setup prints the scratch folder path. Keep using that folder for the files below.

Put your finished three functions in `health.py`. Add imports for `json` and `sys` at the top.
Append this wrapper at the bottom. The guard keeps it from running when a test imports the file.

```python
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin, sys.stdout, sys.stderr))
```

```sh
test -n "${scratch_dir:-}" && cd "$scratch_dir" &&
  printf '%s\n' '{"host":"db","status":204}' '{"host":"web","status":503}' > samples.jsonl &&
  (python3 health.py --summary < samples.jsonl; echo $?) &&
  git add health.py samples.jsonl &&
  git -c user.name=Practice -c user.email=practice@example.invalid commit -qm "add health CLI"
```

Expect `healthy=1 unhealthy=1` and then `1`.
Change 503 to 200 in the sample and run the command and echo again. Expect `healthy=2 unhealthy=0` and `0`.
Restore 503. Save this test as `test_health.py`.

```python
import unittest
from io import StringIO

from health import main


class HealthTest(unittest.TestCase):
    def test_bad_sample_uses_stderr(self):
        out = StringIO()
        err = StringIO()
        code = main(["--summary"], StringIO('{"host":"db","status":"204"}\n'), out, err)
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "invalid sample at line 1\n")
```

```sh
test -n "${scratch_dir:-}" && cd "$scratch_dir" &&
  python3 -B -m unittest -v test_health &&
  git add test_health.py &&
  git -c user.name=Practice -c user.email=practice@example.invalid commit -qm "test invalid sample" &&
  git log --format=%s
```

Expect one passing test and these two commit subjects.

```text
test invalid sample
add health CLI
```

For a fault check, send the invalid sample message to stdout in `main`.
Run the test again. It should fail. Restore stderr and rerun the test.

- [ ] I observed exit codes 0 and 1 with valid samples.
- [ ] My test checks the error message and exit code 2.
- [ ] My local log shows the CLI and test commits.

## Optional: collect real local responses

In the scratch folder, serve only a new `site` folder. The server listens on your machine's loopback address.

```sh
test -n "${scratch_dir:-}" && cd "$scratch_dir" &&
  mkdir site &&
  printf 'ready\n' > site/index.html &&
  python3 -m http.server 8765 --bind 127.0.0.1 --directory site
```

Open a second terminal and move into the folder printed by the setup block.

```sh
cd "/path/printed/by/setup" && test -f health.py && echo ready
```

Continue only if it prints `ready`. Then run these commands.

```sh
ok=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:8765/)
missing=$(curl -sS -o /dev/null -w '%{http_code}' http://127.0.0.1:8765/missing)
printf '%s %s\n' "$ok" "$missing"
printf '{"host":"local","status":%s}\n' "$ok" "$missing" | python3 health.py --summary
echo $?
```

Expect `200 404`, then `healthy=1 unhealthy=1` and exit code `1`.
Press Ctrl-C in the first terminal to stop the server.
