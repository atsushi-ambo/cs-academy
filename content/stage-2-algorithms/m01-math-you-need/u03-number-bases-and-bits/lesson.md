# Number bases and bits

Hex and octal are short ways to write binary. Bitwise operators let one integer carry many yes-or-no flags.

```
bits (high to low): 1 1 1  1 0 1  1 0 1
group of three:      7      5      5      -> 0o755
meaning:            rwx    r-x    r-x     -> rwxr-xr-x
```

Text description: nine permission bits are cut into three groups of three. Each group is one octal digit.
7 is 111 (rwx) and 5 is 101 (r-x), so 0o755 reads rwxr-xr-x.

**Example.** Test, set, clear and toggle a flag with the mask `0b0100`:

```python
value = 0b0011
mask = 0b0100
print((value & mask) != 0)   # False: the flag is off
value = value | mask         # set it
print(value)                 # 7
value = value & ~mask        # clear it
print(value)                 # 3
value = value ^ mask         # toggle it
print(value)                 # 7
```

**Common mistakes.**
- Using `|` to test a flag. OR turns bits on and almost never gives zero. Test with `&`.
- Using `^` to clear a flag. XOR turns an off flag on. Clear with `& ~mask`.
- Writing `0o8`. Octal has only the digits 0 to 7.
- Forgetting that `0xFF` and `255` are the same number written in two ways.
- Expecting Python integers to wrap at 8 bits. Mask with `& 0xFF` to keep the low byte.

**Real work.** `chmod 755` and `ls -l` use permission bits. Log levels, feature switches and network flags are often one integer with a bit per option.
Colours (#ff8800) and MAC addresses are hex. Two's complement explains why a signed byte runs from -128 to 127.

**Summary.** One hex digit is 4 bits and one octal digit is 3 bits. `&` tests and clears, `|` sets, `^` toggles, `<<` and `>>` shift.
In two's complement the top bit counts as a negative place.
