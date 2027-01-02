# Solutions for Two's Complement, Endianness, and Tiny Stack VM

## `encode_twos_complement`

Validate `bits >= 1`, then compute the exact signed range `lo = -(1 << (bits - 1))` and `hi = (1 << (bits - 1)) - 1`. Raise `ValueError` if `value` lies outside `[lo, hi]`. Mask with `(1 << bits) - 1` and format with `format(value & mask, f"0{bits}b")` so both positive and negative values have exact width `bits`.

## `decode_endian_uint`

Ensure `order` is `"big"` or `"little"` and verify every item in `byte_list` is a non-bool integer in `0..255`. Iterate forward for `"big"` and backward (`reversed(byte_list)`) for `"little"`, shifting the accumulator left by 8 bits and ORing each byte. An empty input list returns `0`.

## `run_stack_vm`

Maintain a Python list `stack` and split each instruction string into tokens. Handle `"PUSH n"` by parsing `int(parts[1])`; verify minimum stack depth before executing `"ADD"`, `"SUB"` (`second - top`), `"MUL"`, `"SWAP"`, `"DUP"`, and `"POP"`. Raise `ValueError` on stack underflow, unexpected operands, empty lines, or unknown opcodes, and return the final `stack`.
