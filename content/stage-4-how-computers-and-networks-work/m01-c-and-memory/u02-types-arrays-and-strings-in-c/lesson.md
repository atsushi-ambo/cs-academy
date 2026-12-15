# Types, arrays, and strings in C

## Why

Python hides how many bytes an integer or string occupies. In C, every value has a fixed byte size, arrays are flat contiguous blocks, and strings are null-terminated byte arrays.

## Diagram

```text
char s[4] = "cat";

Address:  1000   1001   1002   1003
Byte:      'c'    'a'    't'   '\0'
Decimal:    99     97    116      0
```

## Example

```c
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    int32_t nums[3] = {10, 20, 30};
    char word[] = "hi";
    printf("sizeof(nums)=%zu sizeof(word)=%zu strlen(word)=%zu\n",
           sizeof(nums), sizeof(word), strlen(word));
    return 0;
}
```

Output: `sizeof(nums)=12 sizeof(word)=3 strlen(word)=2`.

## Common mistakes

- Allocating `strlen(s)` bytes instead of `strlen(s) + 1`, leaving no room for `'\0'`.
- Assuming `uint8_t` grows like Python `int`; it wraps modulo 256.
- Indexing `a[n]` on an array of length `n`—C will not raise `IndexError`.

## Real-world use

Network packets, file formats, and OS system calls all exchange fixed-width integers and bounded byte buffers.

## Summary

Fixed-width types have exact byte sizes, arrays compute element addresses as `base + i * elem_size`, and C strings rely on a trailing `0` byte to mark their end.
