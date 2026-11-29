# Answers for Pipes and redirection

## `keep_lines`

The filter saves the matching lines with their original breaks. With a fixed word, time and extra space are O(n) for n input characters.

Next practice

- Filter a log by an exact level prefix

## `redirect_output`

The copy keeps caller state intact. For f files and n joined characters, time and extra space are O(f + n).

Next practice

- Model a read redirect from a named file

## `warning_count`

Each matching line adds its line-break count, even when the last line has none. For a fixed word, splitting takes O(n) time and extra space for n input characters.

Next practice

- Count error lines in a mixed service log
