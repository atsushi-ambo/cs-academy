# Standard streams and command-line arguments

## Why use different streams?

A log tool can feed a dashboard. The dashboard should receive just the count, even if the tool must report a problem.

## How a command gets data

```text
words after script name -> argv       result -> stdout -> next command
piped log text          -> stdin      error  -> stderr
                                      code   -> shell
```

Text description. The shell gives your script arguments and a stream for input.
The program sends its result and errors to separate streams. The exit code tells the shell how it ended.

## Example

```python
from io import StringIO

def main(argv, stdin, stdout, stderr):
    if len(argv) != 1:
        print("usage: tally PREFIX", file=stderr)
        return 2
    count = 0
    for line in stdin:
        if line.startswith(argv[0]):
            count += 1
    print(count, file=stdout)
    return 0

out = StringIO()
err = StringIO()
print(main(["WARN "], StringIO("WARN disk\nINFO ok"), out, err))
print(repr(out.getvalue()), repr(err.getvalue()))
```

Expected output

```text
0
'1\n' ''
```

## Common mistakes

`sys.argv[0]` is the script name. Pass `sys.argv[1:]` to a parser that expects user arguments.
A printed status is text. Return a number from main, then pass it to `sys.exit`.

## At work

Feed service logs into a script from a pipe. A job can save the result and check the exit code.

## Summary

Read input from stdin. Keep results on stdout and messages on stderr.
Use argparse to name arguments and options.
