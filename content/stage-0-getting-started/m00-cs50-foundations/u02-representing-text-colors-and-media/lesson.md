# How Computers Represent Text, Colors, and Media (ASCII, UTF-8, RGB)

Computers do not have separate tiny drawers for letters, photos, and songs. Deep down, everything is stored as switches that are either off (`0`) or on (`1`)—called **bits**. Group 8 bits together and you get a **byte**, which can represent any whole number from `0` to `255`.

## Why Bits Need Context

Imagine finding the number `65` written on a sticky note with no label. Is it someone's age? A locker number? A temperature? Without **context**, numbers are ambiguous.

Computers face the exact same situation with the byte `65` (`01000001` in binary):

```text
                +--> Calculator app  -->  the number 65
                |
byte: 01000001 -+--> Text editor     -->  the letter 'A'
  (decimal 65)  |
                +--> Grayscale photo -->  a dim gray pixel (65 / 255)
```

File extensions (`.txt`, `.png`, `.wav`) and program code tell the computer *how* to interpret those bytes.

## Text: ASCII and Python's `ord` / `chr`

Early engineers agreed on a shared table called **ASCII** that assigns numbers `0`–`127` to English letters, digits, and punctuation:
- `'A'` = `65`, `'B'` = `66`, `'C'` = `67`
- `'a'` = `97`, `'b'` = `98`
- `'0'` = `48`, `' '` (space) = `32`

Python gives you two built-in bridges between characters and their integer **code points**:
- `ord("A")` returns `65` (character -> number).
- `chr(65)` returns `"A"` (number -> character).

```python
codes = [72, 105]
message = "".join(chr(code) for code in codes)  # "Hi"
```

## Going Global with Unicode and UTF-8

ASCII only covers 128 symbols, so it cannot express Japanese, Korean, Arabic, accents, or emoji. **Unicode** solves this by assigning every character in the world a unique code point.

**UTF-8** is the encoding used almost everywhere on the web. It is *variable-length*, keeping common English bytes tiny while still supporting every language:

| Example text | `len(text)` (characters) | `len(text.encode("utf-8"))` (bytes) | Typical bytes per char |
| --- | ---: | ---: | ---: |
| `"Hi"` | 2 | 2 | 1 byte (ASCII) |
| `"あいう"` | 3 | 9 | 3 bytes (Japanese) |
| `"🚀"` | 1 | 4 | 4 bytes (Emoji) |

Notice the crucial distinction: **`len(text)` counts human characters, while `len(text.encode("utf-8"))` counts storage bytes.**

## Colors: Pixels, RGB, and `#RRGGBB` Hex

A digital image is a rectangular grid of tiny lights called **pixels**. On a screen, each pixel blends **Red**, **Green**, and **Blue** light—one byte (`0`–`255`) per color channel:
- `(255, 0, 0)` = bright red (`#FF0000`)
- `(0, 255, 255)` = bright cyan (`#00FFFF`)
- `(255, 128, 0)` = vivid orange (`#FF8000`)

Web designers write those three bytes using **hexadecimal** (base 16: `0–9` then `A–F`), so every byte fits neatly into **exactly two digits** (`00` through `FF`).

To keep bad inputs from producing impossible colors like `#12C-50F`, we apply **clamping**:

```python
def clamp(value):
    return max(0, min(255, value))
```

## Worked Trace: `rgb_to_hex(-5, 300, 15)`

Let us trace each channel step by step:

| Channel | Input | After `max(0, min(255, v))` | `f"{v:02X}"` |
| --- | ---: | ---: | --- |
| Red (`r`) | -5 | 0 | `"00"` |
| Green (`g`) | 300 | 255 | `"FF"` |
| Blue (`b`) | 15 | 15 | `"0F"` |

Joining them with a leading `#` produces `"#00FF0F"`.

## Raw Image and Audio Size Intuition

Because media is just numbers, you can estimate uncompressed file sizes with basic multiplication:
- **Uncompressed RGB photo** (1920 × 1080 pixels, 3 bytes per pixel): `1920 * 1080 * 3 ≈ 6.2 MB` for a single frame!
- **Uncompressed CD-quality stereo audio** (44,100 samples/sec × 2 channels × 2 bytes/sample): `176,400 bytes/sec ≈ 10.6 MB/minute`!

That is why formats like JPEG, PNG, and MP3 exist: to **compress** repeating patterns without throwing away what our eyes and ears care about.

## Common Mistakes to Watch Out For

1. **Using `str(code)` instead of `chr(code)`**: `str(65)` gives the two-character string `"65"`, not the letter `"A"`.
2. **Assuming 1 character = 1 byte**: That only holds for pure ASCII. In UTF-8, `"あ"` takes 3 bytes and `"🚀"` takes 4.
3. **Forgetting leading zeros in hex**: Writing `f"{15:X}"` produces `"F"` instead of `"0F"`, turning `#00FF0F` into an invalid color code. Always use `:02X`.
4. **Skipping clamping**: Passing `300` directly to `f"{300:02X}"` outputs `"12C"` (3 digits!) instead of capping at `"FF"`.

## ポイント要約（日本語）

- **文脈（コンテキスト）が意味を決める**：同じ 1 バイト `65`（`01000001`）でも、数値の `65`・文字の `'A'`・画像の暗さ `65/255` のいずれにもなり得る。
- **ASCII と `ord` / `chr`**：英数字と基本記号は `ord("A") == 65`、`chr(65) == "A"` のように整数と相互変換できる。
- **Unicode と UTF-8**：`len(text)` は文字数、`len(text.encode("utf-8"))` はバイト数。UTF-8 では英数字は **1バイト**、日本語は主に **3バイト**、絵文字は **4バイト**。
- **RGB と16進カラー（`#RRGGBB`）**：各色 `0..255` に **クランプ**（`max(0, min(255, v))`）し、ゼロ埋め2桁の大文字16進数 `f"{v:02X}"` で表現する。
- **メディア容量の直感**：非圧縮のフルHD RGB画像は1枚あたり約 **6.2 MB**、非圧縮ステレオ音声は1分あたり約 **10.6 MB**。だからJPEGやMP3のような圧縮が不可欠になる。
