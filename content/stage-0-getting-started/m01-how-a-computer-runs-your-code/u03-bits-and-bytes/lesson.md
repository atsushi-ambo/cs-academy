# Bits and bytes: numbers in binary

Every file, picture and network address is stored as bits. Knowing how binary numbers work
explains file sizes, IP addresses, permissions and why an 8-bit value stops at 255.

```
place value:   128  64  32  16   8   4   2   1
bits:            0   0   0   0   1   1   0   1     ->  8 + 4 + 1 = 13
```

Text description: the eight boxes show the worth of each place in one byte, from 128 on the left to 1 on the right.
A 1 means the place counts. The byte 00001101 is 13.

**Example.** To write 13 in binary, halve and keep remainders: 13 -> 6 r1 -> 3 r0 -> 1 r1 -> 0 r1.
Read the remainders from the last one to the first: 1101.

```python
def to_binary(n):
    if n == 0:
        return "0"
    bits = ""
    while n > 0:
        bits = str(n % 2) + bits
        n = n // 2
    return bits
```

**Common mistakes.**
- Adding digits at the right end of the text. The first remainder is the last digit, so new digits go on the left.
- Thinking 8 bits reach 256. They hold 256 patterns, but the biggest number is 255 because 0 is one pattern.
- Forgetting 0. The loop `while n > 0` never runs for 0, so return "0" yourself.
- Writing `int("101")` and expecting 5. You need `int("101", 2)`.

**Real work.** An IPv4 address is four bytes (each 0 to 255). A 1 GB file is about eight billion bits.
Colour values, port numbers and permission flags are all small binary numbers.

**Summary.** n bits hold 2 ** n patterns and the biggest number is 2 ** n - 1. To go from a number to binary,
halve and collect remainders. To go back, double the total and add each digit.
