# Practice solutions

## `to_base`

Divide by the base, keep the remainder as a digit, and put each new digit on the left. A text of digit characters
turns the remainder 10 to 15 into a to f. Zero needs its own answer, because the loop would not run.
For k output digits, the loop makes k passes. Putting each digit on the left copies the existing string, for Θ(k²) character work and O(k) space.

## `describe_mode`

Nine permission bits are tested from the highest, 0o400, down to the lowest, 0o001. The mask `1 << (8 - i)` points at bit
number 8 - i, and the same index picks the letter from `rwxrwxrwx`. Time and space are O(1), because there are always nine bits.

## `update_flags`

OR with `turn_on` sets those bits. AND with `~turn_off` clears the bits of `turn_off`. Order matters: clearing last means a bit
in both masks ends up off. For k-bit Python integers, these bitwise operations take O(k) time and O(k) space.

## `count_bits`

`n & 1` reads the lowest bit and `n >> 1` drops it. A number with k bits takes k passes, so time is O(k) = O(log n) and space is O(1).

## `to_signed`

If the top bit is on, the pattern stands for `value - 2 ** bits`. Otherwise the value is already right.
Time and space are O(1) for fixed widths.

## Next practice

LeetCode Explore: Introduction to Bit Manipulation (Number of 1 Bits, Single Number, Reverse Bits).
Exercism: All Your Base, Secret Handshake.
