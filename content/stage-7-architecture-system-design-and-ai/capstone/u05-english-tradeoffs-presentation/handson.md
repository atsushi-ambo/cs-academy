# Hands-on · time your five-minute English script

Create a scratch directory for your script:

```sh
cap_dir=$(mktemp -d) && cd "$cap_dir" && pwd
```

Save a draft speaker script in `$cap_dir/script.txt` (or start with this short sample and expand it to ~600 words):

```sh
cat <<'EOF' > "$cap_dir/script.txt"
Today I will present our Support Ticket Triage Service and its key architectural trade-offs.
We chose SQLite over managed Postgres for v1 to minimize operational overhead.
The trade-off is lower concurrent write throughput, which we mitigate with short transactions and a 50 QPS migration trigger.
In production drills, our CI fallback gate cut incident MTTR to 18 minutes.
EOF
```

Check your word count and estimated duration at 130 WPM:

```sh
python3 - "$cap_dir/script.txt" <<'PY'
import math, sys
words = open(sys.argv[1]).read().split()
secs = math.ceil(len(words) / 130 * 60) if words else 0
print(f"words={len(words)} est_seconds={secs} target=240..300")
PY
```

- [ ] Expand `script.txt` until `est_seconds` lands between `240` and `300`.
- [ ] Rehearse the script aloud once with a timer and note any sentences where you stumbled.
- [ ] Practice answering one tough Q&A prompt ("Why not Postgres from day one?") in 3 sentences using Direct Answer -> Evidence -> Next Step.
