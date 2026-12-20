# Files, folders, and paths

## Why & mental model

Two jobs can both write a file named `state.txt`. The **path** tells you which job wrote it and where it lives. Think of the filesystem as an inverted tree rooted at `/` (`root`), and your process as holding one cursor called the **working directory**. Every lookup starts either from the root (absolute) or from that cursor (relative).

## Map and comparison

```text
/                         <- root directory
+-- team/
    +-- logs/             <- suppose working directory is /team/logs
    +-- alerts.txt        <- target file
```

| Path form | Starts with | Starting point | Example from `/team/logs` |
| --- | --- | --- | --- |
| Absolute path | `/` | Root `/` | `/team/alerts.txt` |
| Relative path | name or `.` | Working directory | `../alerts.txt` |
| Current marker `.` | `.` | Stays in same folder | `./run.log` |
| Parent marker `..` | `..` | Steps up one folder | `..` -> `/team` |

## Worked step-by-step trace

Suppose your working directory is `/team/logs` and you resolve `../alerts.txt`:

1. **Choose start**: the path does not begin with `/`, so start at working directory `["team", "logs"]`.
2. **Read `..`**: step up to the parent by popping `"logs"` -> `["team"]`.
3. **Read `alerts.txt`**: append `"alerts.txt"` -> `["team", "alerts.txt"]`.
4. **Join with `/`**: result is `/team/alerts.txt` (same file as `folder + "/alerts.txt"` when `folder = "/team"`).

```python
folder = "/team"
print(folder + "/alerts.txt")  # /team/alerts.txt
```

## Common mistakes & edge cases

- **Leading vs middle slash**: `/` in the middle separates names (`team/alerts.txt` is still relative). Only a leading `/` makes a Unix path absolute.
- **`..` at the root**: going up from `/` stays at `/`—there is no parent above root.
- **Extra slashes or `.` segments**: `/team//./logs/` normalizes to `/team/logs`, though `..` in real OS lookups can behave subtly around **symbolic links** and permissions.
- **String `+` concatenation**: manual `folder + "/" + name` breaks if `folder` already ends in `/` or on Windows `\`.

## Practical & interview takeaway

In production scripts, if a background job launches from a new working directory, relative paths like `state.txt` silently point to a different folder—use absolute paths or `pathlib.Path` in Python. In coding interviews, path normalization (e.g., LeetCode "Simplify Path") uses the exact stack trace above: split on `/`, ignore `""` and `.`, pop on `..`, and push normal names.

## ポイント要約（日本語）

- ファイルシステムは `/`（ルート）を頂点とする木構造で、先頭が `/` なら**絶対パス**、それ以外は作業ディレクトリ起点の**相対パス**。
- `.` は現在のフォルダ、`..` は親フォルダを表し、`/` ではそれ以上戻らない。
- 実務では作業ディレクトリが変わると相対パスが別ファイルを指すため、`pathlib` や絶対パスで安全に扱う。
