# Pipes and redirection

## Why & mental model

One tool can pick lines from a log; a second tool can count them. Every command has three numbered I/O channels (**file descriptors**): `0` (`stdin`, input), `1` (`stdout`, normal output), and `2` (`stderr`, errors). A **pipe** (`|`) wires `stdout` of one command into `stdin` of the next, while redirections connect streams to files.

## Flow and operators

```text
server.log --(stdin: 0)--> grep WARN --(stdout: 1)--> wc -l --(stdout: 1)--> count.txt
                               \
                                (stderr: 2) --> terminal
```

| Operator | Effect | Target | Existing file |
| --- | --- | --- | --- |
| `cmd1 \| cmd2` | `cmd1` stdout -> `cmd2` stdin | `1 -> 0` | n/a |
| `< file` | Read stdin from `file` | `stdin` (0) | unchanged |
| `> file` | Write stdout to `file` | `stdout` (1) | **truncates** first |
| `>> file` | Append stdout to `file` | `stdout` (1) | keeps old text |
| `2> err.log` | Write stderr to `err.log` | `stderr` (2) | truncates |
| `2>&1` | Send stderr to stdout's destination | `2 -> 1` | depends on `>` / `>>` |

## Worked step-by-step trace

Trace `grep WARN < server.log | wc -l > count.txt`:

1. **Shell opens redirections first**: binds `server.log` to `grep`'s `stdin`, creates/truncates `count.txt` for `wc`'s `stdout`, and connects `grep` to `wc` via a pipe.
2. **`grep WARN`** emits matching lines (`"WARN west\nWARN east\n"`) to `stdout`; errors still print to `stderr` on the terminal.
3. **`wc -l`** counts line breaks (`2`) and writes `2` to `count.txt`.

```python
filtered = "WARN west\nWARN east\n"
print(filtered.count("\n"))  # 2
```

## Common mistakes & edge cases

- **Pipes carry `stdout` only**: use `cmd 2>&1 | grep err` if `stderr` must enter the pipe.
- **Order matters**: redirections evaluate left to right. Write `> out.log 2>&1`, not `2>&1 > out.log` (which leaves `stderr` on the terminal).
- **Truncating your own input**: `sort data.txt > data.txt` empties `data.txt` *before* `sort` reads it. Write to a different file first.

## Practical & interview takeaway

Separating `stdout` (report data) from `stderr` (diagnostics) keeps CI logs and automated job reports clean. Knowing FDs `0`, `1`, `2` and left-to-right redirection order is a staple of Linux debugging interviews.

## ポイント要約（日本語）

- コマンドには `stdin` (0)、`stdout` (1)、`stderr` (2) の3つのストリームがある。
- `|` は左の `stdout` を右の `stdin` へつなぎ、`<`、`>`（上書き）、`>>`（追記）はファイルとつなぐ。
- `>` は実行前にファイルを空にするため同じファイルを入力と出力に同時に使わない。`> file 2>&1` の順番に注意。
