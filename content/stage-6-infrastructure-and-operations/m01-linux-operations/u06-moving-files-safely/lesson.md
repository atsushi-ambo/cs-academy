# Moving files safely

## Why
A dropped connection may leave part of a new report on the server. Readers need complete files.

## Transfer and publish

```text
local count.txt -> remote count.txt.part -> check digest -> remote count.txt
```

Upload the file to a temporary name. Compare its content with the original before you rename it.

## Example

```python
from hashlib import sha256

original = b"12"
copied = b"21"
print(sha256(original).hexdigest() == sha256(copied).hexdigest())
```

Expected output:

```text
False
```

## Common mistakes
scp takes a source first and a destination second. For sftp, put sends and get receives.
The remote working directory can differ from the local working directory.
A copy with the right length can still have the wrong contents.

## Real-world use
Use a unique temporary name to receive a report. Verify the trusted digest and publish without overwriting another report.

## Model explanation
I upload from my machine to a temporary name on the server. I compare the copied file's digest with the trusted original. I publish only after it matches and the final name is available.

## Summary
Check the host, choose the direction, check the bytes, then give the copy its final name.
