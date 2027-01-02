# Terminal Lab: Your Very First Interactive Script

Open a macOS or Linux terminal. This lab uses a temporary folder so your workspace stays clean.

## 1. Create and run a tiny greeting & adder script

```sh
lab=$(mktemp -d "${TMPDIR:-/tmp}/first-py.XXXXXX")
cat <<'EOF' > "$lab/hello.py"
# A tiny interactive Python program
name = input("Your name: ").strip()
first = int(input("First number: ").strip())
second = int(input("Second number: ").strip())
print(f"Hello, {name}! {first} + {second} = {first + second}")
EOF
printf 'Aoi\n 12 \n8\n' | python3 "$lab/hello.py"
```

Expected output (prompts appear before the result line):

```text
Your name: First number: Second number: Hello, Aoi! 12 + 8 = 20
```

## 2. Break it on purpose and read the error calmly

Run a one-liner that triggers a `TypeError`:

```sh
python3 -c 'level = 3; print("Lv." + level)'
```

Read the **last line** of the error message. Notice it tells you the exact error type (`TypeError`) and why (`can only concatenate str (not "int") to str`).

Now run the f-string fix:

```sh
python3 -c 'level = 3; print(f"Lv.{level}")'
```

Expected output:

```text
Lv.3
```

## 3. Clean up

```sh
rm -rf "$lab"
```

## Checklist

- [ ] You ran `hello.py` with `python3` and saw `Hello, Aoi! 12 + 8 = 20`.
- [ ] You triggered and read a `TypeError` calmly from the bottom line.
- [ ] You fixed it with an f-string and saw `Lv.3`.
