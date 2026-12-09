# Hands-on · compare Base62 counter IDs and SHA-256 truncation

This is optional. Run Python 3 in your terminal to compare a counter-based Base62 code with a truncated SHA-256 hash.

```sh
python3 -c '
import hashlib
url = "https://example.com/articles/system-design"
digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:7]
print("sha256_prefix:", digest)
print("base62_keyspace_7:", 62 ** 7)
'
```

Expect a 7-character hex prefix and `3521614606208` for `62 ** 7`.
Notice that 7 hex characters only give `16 ** 7 = 268,435,456` combinations, whereas 7 Base62 characters give over 13,000x more combinations.

- [ ] Run the snippet and compare `16 ** 7` vs `62 ** 7`.
- [ ] Append `?ref=1` to `url` and observe how the SHA-256 prefix changes completely.
