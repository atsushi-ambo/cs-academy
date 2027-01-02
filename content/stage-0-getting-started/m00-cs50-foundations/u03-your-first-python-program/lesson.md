# Your Very First Python Program: Output, Input, Variables, and Tracing

## Why start this small?

Every ambitious piece of software — from search engines to games — is built out of the same tiny moves: show something to the user (**output**), receive something from the user (**input**), remember values in labeled spots (**variables**), and step through instructions from top to bottom. If you can read those four moves fluently and **trace** every line without guessing, you already think like a Python programmer.

## Output, quotes, comments, and top-to-bottom order

In Python, `print(...)` sends text to your screen. Text inside matching quotes (`"..."` or `'...'`) is a **string** (`str`). A line starting with `#` is a **comment** — Python skips it completely so you can leave notes for your future self (or temporarily switch off a line to test a change).

```python
# Greet a learner at the terminal
print("Step 1: Starting")
# print("Skipped line")
print("Step 2: Ready!")
```

Python does not jump around randomly. It starts at line 1 and moves down one line at a time, updating state as it goes.

## Variables as labeled boxes & reassignment

Think of a **variable** as a labeled box sitting on a shelf. Writing `score = 10` does **not** state an eternal math equation — it puts the number `10` inside the box labeled `score`. Assigning a new value (`score = 25`) is **reassignment**: the old value falls out and the new value takes its place.

```text
  Line 1: score = 10       Line 2: saved = score       Line 3: score = 25
  +-----+                  +-----+   +-----+           +-----+   +-----+
  |  10 |                  |  10 |   |  10 |           |  25 |   |  10 |
  +-----+                  +-----+   +-----+           +-----+   +-----+
   score                    score     saved             score     saved
```

Notice that `saved` did not become magically tied to `score`. It simply received its own copy of `10`.

## f-strings and input() with int()

When you want to mix text and variables cleanly, use an **f-string** — put an `f` directly before the opening quote, and place variables or expressions inside `{...}`:

```python
item = "Matcha"
price = 450
qty = 2
print(f"{item} x{qty} = {price * qty} JPY")  # Matcha x2 = 900 JPY
```

To ask the user for data, call `input("Prompt: ")`. Remember this golden rule: **`input()` always returns a string (`str`)**, even when someone types `42`! If you want math instead of text gluing, strip spaces and convert with `int(...)`:

```text
  Keyboard: " 12 "  --->  input()  --->  " 12 " (str)  --->  int(s.strip())  --->  12 (int)
```

## Reading your first 3 error types calmly

Error messages look scary at first, yet they are genuinely helpful signposts. Read the **bottom line first** to see the error type and message:

| Error type | What it means | Classic example | Calm first fix |
| --- | --- | --- | --- |
| `SyntaxError` | Python could not read the grammar of the line | `print("Hi)` (missing closing quote) | Check quotes, parentheses, and colons near the `^` pointer |
| `NameError` | You used a variable name that does not exist yet | `print(usr_name)` instead of `user_name` | Check spelling, letter case, and line order |
| `TypeError` | The types do not fit the operation | `"Lv." + 3` (`str` + `int`) | Use an f-string or convert with `int()` / `str()` |

## Worked step-by-step trace

Let's trace this four-line program the same way CS Academy's `🔍 Trace` button does:

```python
raw_a = " 7 "
raw_b = "3"
total = int(raw_a.strip()) + int(raw_b.strip())
print(f"Total: {total}")
```

| After line | `raw_a` | `raw_b` | `total` | Output so far |
| --- | --- | --- | --- | --- |
| 1 | `" 7 "` | — | — | *(none)* |
| 2 | `" 7 "` | `"3"` | — | *(none)* |
| 3 | `" 7 "` | `"3"` | `10` | *(none)* |
| 4 | `" 7 "` | `"3"` | `10` | `Total: 10` |

Tracing removes guesswork. Whenever a line surprises you, pause and write one row like this table.

## Common mistakes & edge cases

- **Forgetting the `f` on an f-string**: `print("Hello, {name}")` prints the literal curly braces `{name}` instead of the variable's value.
- **Gluing text digits**: `"20" + "5"` gives `"205"`, and `"4" * 2` gives `"44"` — convert to `int` before calculating.
- **Spaces around numbers**: `int(" 12 ")` actually works in Python, and calling `.strip()` makes your intent crystal clear when cleaning user input.
- **Using a variable before assigning it**: Python reads top to bottom, so referencing `score` on line 1 when `score = 10` is on line 2 raises a `NameError`.

## ポイント要約（日本語）

- Python はファイルを**上から下へ1行ずつ**実行し、`#` で始まる行は**コメント**として無視する。
- **変数**はラベル付きの箱で、`=` は右の値を左の箱に入れる操作。**再代入**しても先にコピーした別の変数は連動して変わらない。
- 文字列に変数や計算式を埋め込むときは **f-string**（`f"...{式}..."`）を使うと読みやすく安全。
- `input()` は数字を入力しても**必ず `str`（文字列）を返す**。計算する前に `.strip()` や `int()` で**型変換**する。
- `SyntaxError`（文法ミス）・`NameError`（未定義や綴りミス）・`TypeError`（型の不一致）は落ち着いて最後の行から読み、**トレース**で変数の値を1行ずつ確認する。
