# Pipes and redirection

## Why
One tool can pick lines from a log. A second tool can count them.

## Flow
```text
server.log -- stdin --> grep -- stdout --> wc -- stdout --> count.txt
                          \
                           stderr --> terminal
```
Grep reads the file, and wc reads grep's output. The terminal can still show errors.

## Example
```python
filtered = "WARN west\nWARN east\n"
print(filtered.count("\n"))
```
This prints `2`. The count follows the line breaks in the filtered stream.

## Common mistake
A pipe normally takes stdout only. Use `2>&1` if you want stderr to share stdout's current destination.
A single `>` can clear old text before the command writes anything. Use `>>` to keep old text.

## At work
Filter and count failed jobs. Write the count to a report and keep errors separate from report data.

## Summary
Use `|` to connect commands. Use `<`, `>`, or `>>` to connect a stream to a file.

## Model answer

The file server.log supplies stdin to grep. Grep sends matching lines through the pipe, and wc counts their line breaks. The count goes into count.txt. Error messages keep their usual destination.
