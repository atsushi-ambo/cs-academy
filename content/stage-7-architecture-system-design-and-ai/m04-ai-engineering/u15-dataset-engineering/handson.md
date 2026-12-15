# Hands-on · run a dataset dedup, quality, and leakage audit in your terminal

This is optional. Run the snippet below with `python3` to clean a small corpus and audit an eval split.

```sh
python3 - <<'PY'
import hashlib
import re

raw_train = [
    "Reset user API token from the billing tab.",
    "  reset   user api token from the billing tab. ",
    "### 0000 --- !!!!",
    "Rotate service keys every ninety days in production.",
]
eval_set = [
    "Explain how to rotate service keys every ninety days.",
    "Summarize quarterly uptime metrics.",
]

seen = set()
clean_train = []
for text in raw_train:
    canon = " ".join(text.lower().split())
    digest = hashlib.sha256(canon.encode()).hexdigest()
    chars = [c for c in text if not c.isspace()]
    alpha_ratio = sum(c.isalpha() for c in chars) / len(chars) if chars else 0.0
    if digest not in seen and alpha_ratio >= 0.5 and len(canon) >= 20:
        seen.add(digest)
        clean_train.append(canon)

def ngrams(text, k=3):
    toks = re.findall(r"[a-z0-9]+", text.lower())
    return {tuple(toks[i : i + k]) for i in range(max(0, len(toks) - k + 1))}

train_grams = set().union(*(ngrams(t) for t in clean_train))
for idx, ev in enumerate(eval_set):
    ev_grams = ngrams(ev)
    containment = len(ev_grams & train_grams) / len(ev_grams) if ev_grams else 0.0
    print(f"eval[{idx}] containment={containment:.2f} | text={ev}")

print("Kept train rows:", len(clean_train))
PY
```

Expect `Kept train rows: 2` and `eval[0]` to show non-zero 3-gram containment against `clean_train`.

- [ ] Run the script and confirm the duplicate and symbol-only rows are dropped.
- [ ] Lower `k=3` to `k=2` in `ngrams` and observe how containment sensitivity increases.
- [ ] Add a repeated-line spam string like `"retry\nretry\nretry\nretry"` and filter it out.
