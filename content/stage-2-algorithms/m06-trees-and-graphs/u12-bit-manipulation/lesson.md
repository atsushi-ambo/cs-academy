# Bit manipulation techniques

## Why

Operating directly on bits lets you pack sets of flags into one integer, cancel duplicate values in O(1) memory with XOR, and iterate over subsets cleanly with bitmasks.

## Core idioms

| Operation | Expression |
| --- | --- |
| Test bit `i` | `(mask >> i) & 1` |
| Set bit `i` | `mask \| (1 << i)` |
| Clear bit `i` | `mask & ~(1 << i)` |
| Toggle bit `i` | `mask ^ (1 << i)` |
| Clear lowest 1-bit | `n & (n - 1)` |
| Isolate lowest 1-bit | `n & -n` |
| Power of two | `n > 0 and (n & (n - 1)) == 0` |

## Common mistakes

- Forgetting `n > 0` in the power-of-two check (`0 & -1 == 0`).
- Writing `mask & (1 << i)` (isolates bit `i`) instead of `mask & ~(1 << i)` (clears bit `i`).
- Forgetting operator precedence: `&`, `|`, `^` bind looser than `+` and `-`, so parenthesize bit expressions.

## At work

Bitmasks appear in Unix file permissions, TCP/IP header flags, Bloom filters, Fenwick trees (`i += i & -i`), and state-compression DP.

## Model explanation

Subtracting 1 from a positive integer borrows across any trailing zeros until it reaches the lowest 1-bit, flipping that bit to 0 and turning all lower 0-bits into 1s while leaving all higher bits unchanged. Taking the bitwise AND with the original n preserves every higher bit and zeros out the lowest 1-bit and all bits below it. Thus n & (n - 1) removes exactly one set bit.
