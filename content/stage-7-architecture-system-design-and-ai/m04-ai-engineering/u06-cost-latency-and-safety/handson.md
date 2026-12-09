# Hands-on · estimate spend and test PII redaction locally

This is optional. Run the snippet below with `python3` to compare model pricing and verify email
and phone redaction on sample text.

```sh
python3 - <<'PY'
import re

def cost(in_tok, out_tok, in_rate, out_rate):
    return round((in_tok * in_rate + out_tok * out_rate) / 1_000_000, 6)

print("small model:", cost(2000, 500, 0.5, 1.5))
print("large model:", cost(2000, 500, 3.0, 15.0))

sample = "Reach me at alex@example.org or 415-555-0199."
clean = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[EMAIL]", sample)
clean = re.sub(r"\b\d{3}-\d{3}-\d{4}\b", "[PHONE]", clean)
print("redacted:", clean)
PY
```

Expect `small model: 0.00175`, `large model: 0.0135`, and `redacted: Reach me at [EMAIL] or [PHONE].`.

- [ ] Run the script and compare small vs large model cost for the same token counts.
- [ ] Verify both the email address and phone number are replaced.
- [ ] Try a non-matching number like `12-34` and confirm it stays untouched.
