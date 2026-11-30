# Build a server health-check CLI

## Why
An on-call desk gets saved response records. One terminal command should summarize them and report failures clearly.

## Diagram
```text
stdin -> parse JSON Lines -> count 2xx -> stdout + exit 0 or 1
             |
             +-> input error -> stderr + exit 2
```

The tool reads one sample per nonblank line. Valid data leads to a summary. An input error skips the summary.

## Example
```python
import json

row = json.loads('{"host":"web","status":204}')
print(row["host"], 200 <= row["status"] < 300)  # web True
```

In the project, verify both the object shape and field types before comparing the status.

## Common mistakes
- Checking for 200 alone misses other successful codes.
- Converting a quoted status with int hides a broken input contract.
- Printing a total before validating the last row can leave a partial report.
- The shell reads a program's exit code. Printing a number does not set it.

## Real-world use
A scheduled job can read samples from a saved monitoring run. It can flag code 1 and log input errors separately.
A test can use StringIO in place of the shell streams.

## Summary
Parse, validate, count, and report. Test with saved input and use small, local Git commits to record the work.
