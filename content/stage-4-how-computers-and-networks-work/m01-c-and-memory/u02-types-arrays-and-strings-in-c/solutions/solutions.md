# Practice solutions

## `reverse_c_string`

Locate the first null terminator `0` with `buf.index(0)`, reverse only the slice `buf[:end]`, and concatenate `buf[end:]` so the terminator and trailing bytes stay untouched.

## `bounded_strcpy`

Take at most `buf_size - 1` characters from `src_text`, convert each to its ASCII byte with `ord()`, and pad the remaining slots with `0` so the buffer is always null-terminated and of length `buf_size`.
