# Solutions for Text, Colors, and Media

## `decode_ascii_codes`

Convert each integer code to its character using `chr(code)`, then join them together with `"".join(...)`. Passing an empty list `[]` cleanly returns `""`.

## `rgb_to_hex`

Clamp each color channel independently using `max(0, min(255, value))` so negative numbers become `0` and values above `255` become `255`. Format each byte with `:02X` so every channel occupies exactly two uppercase hexadecimal digits, prefixed by `#`.

## `utf8_byte_size`

Encode the string using UTF-8 (`text.encode("utf-8")`) and take `len(...)` of the resulting `bytes` object. This measures storage bytes rather than Unicode character count.
