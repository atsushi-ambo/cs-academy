# Answers for What a program is: source code, interpreter, process

## `count_statements`

Split the text into lines and trim whitespace with `strip()`. Skip empty strings and lines starting with `#`. Each remaining line is one statement. Time and extra space are O(n) for n characters.

Next practice

- Count comment lines separately from code lines

## `run_mini_program`

A dictionary models process memory (variable names to integers). Each line is split into a command and arguments, updating memory or recording output. Time is O(n) for n lines.

Next practice

- Add a `SUB` command to subtract from a variable
