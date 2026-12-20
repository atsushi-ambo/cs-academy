# Your first shell commands (pwd, ls, cd, mkdir)

## Why & mental model

Every developer uses the terminal to move around projects, inspect files, and create folders quickly without clicking through menus. Think of the shell as a keyboard interface with one hidden piece of state: your **current working directory**. `pwd` reads that state, `ls` inspects its contents, `cd` moves it, and `mkdir` adds a new subdirectory inside it.

## Command map

| Command | Meaning | Common flags / arguments | Example |
| --- | --- | --- | --- |
| `pwd` | Print working directory | (none) | `pwd` -> `/home/user` |
| `ls` | List directory entries | `-a` (show hidden `.` files), `-l` (details) | `ls -la` |
| `cd` | Change working directory | `<dir>`, `~` (home), `..` (parent), `-` (previous) | `cd ..` |
| `mkdir` | Make directory | `<dir>`, `-p` (create missing parents) | `mkdir -p src/api` |

## Worked step-by-step trace

Trace each command starting from your home directory `/home/user`:

```sh
pwd          # Step 1: prints /home/user
mkdir notes  # Step 2: creates /home/user/notes (still in /home/user)
cd notes     # Step 3: moves working directory to /home/user/notes
pwd          # Step 4: prints /home/user/notes
ls -a        # Step 5: prints . and .. (plus any hidden dotfiles)
cd ..        # Step 6: returns to /home/user
```

Notice that `mkdir notes` creates the folder *without* moving you into it; only `cd notes` updates where `pwd` points.

## Common mistakes & edge cases

- **Hidden dotfiles**: `ls` omits names starting with `.` (like `.git` or `.env`). Always pass `ls -a` when checking if a folder is truly empty or initialized as a Git repo.
- **Spaces in names**: `mkdir my notes` creates **two** folders (`my` and `notes`). Quote names with spaces: `mkdir "my notes"` and `cd "my notes"`.
- **Nested or existing folders**: `mkdir a/b` fails if `a` does not exist yet (use `mkdir -p a/b`), and plain `mkdir notes` errors if `notes` already exists.
- **Relative vs home**: `cd notes` looks inside the current folder; `cd ~/notes` starts from your home directory regardless of where you are.

## Practical & interview takeaway

Whenever a build script, container, or SSH session fails with `No such file or directory`, run `pwd` and `ls -la` first—nine times out of ten you are simply in the wrong working directory or looking at a hidden dotfile. Knowing `mkdir -p` and `cd -` (jump back to previous directory) also speeds up daily debugging and deployment scripts.

## ポイント要約（日本語）

- シェルは常に1つの「作業ディレクトリ」を保持しており、`pwd` で確認、`ls` で一覧表示、`cd` で移動、`mkdir` で新規作成する。
- `.git` や `.env` のようなドット始まりの隠しファイルは通常の `ls` に出ないため、`ls -a` を使う。
- 空白を含む名前は引用符で囲み、階層をまとめて作る場合は `mkdir -p` を使う。
