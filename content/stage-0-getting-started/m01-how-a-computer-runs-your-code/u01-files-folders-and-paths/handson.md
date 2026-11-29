    # Home terminal lab

    Use a macOS or Linux terminal. The commands use a new temporary folder.
    The parentheses keep the directory change inside this group.
    `&&` runs the next command only if the first one works.

    ```sh
    (
      lab=$(mktemp -d "${TMPDIR:-/tmp}/paths-lab.XXXXXX") || exit 1
      mkdir "$lab/red" "$lab/blue" || exit 1
      printf '%s
' green > "$lab/red/state.txt"
      printf '%s
' ready > "$lab/blue/state.txt"
      cd "$lab/blue" && cat ./state.txt
      cat ../red/state.txt
      cat "$lab/blue/state.txt"
    )
    ```

    `mkdir` makes folders. `cd` changes folders. `cat` shows file text.
    `printf '%s
'` writes text and one line break. `>` sends its output into a file.
    `$(...)` takes command output. `$lab` reads the saved path.
    `${TMPDIR:-/tmp}` uses your system's temp path, with `/tmp` as a fallback.

    Expect `ready`, `green`, and `ready`, each on its own line.
    Swap `./state.txt` for `../red/state.txt` and predict the new first line.
    Check that you can say which two paths reached the same file before the edit.
