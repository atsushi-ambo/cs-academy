# Hands-on · compute a delta sync diff with SHA-256 chunks

This is optional. Run Python 3 in your terminal to compare two versions of a file split into 8-byte chunks.

```sh
python3 -c '
import hashlib
def chunk_hashes(b, size=8):
    return [hashlib.sha256(b[i:i+size]).hexdigest()[:8] for i in range(0, len(b), size)]

v1 = b"AAAAAAAA" + b"BBBBBBBB" + b"CCCCCCCC"
v2 = b"AAAAAAAA" + b"BBXXXXBB" + b"CCCCCCCC"
h1, h2 = chunk_hashes(v1), chunk_hashes(v2)
delta = [h for h in h2 if h not in set(h1)]
print("v1:", h1)
print("v2:", h2)
print("upload_only:", delta)
'
```

Expect only 1 of the 3 chunk hashes to appear in `upload_only`.

- [ ] Run the snippet and verify that chunks 0 and 2 match across versions.
- [ ] Insert 1 byte at the very beginning of `v2` and observe why fixed-size chunking shifts every boundary (motivating rolling-hash content-defined chunking).
