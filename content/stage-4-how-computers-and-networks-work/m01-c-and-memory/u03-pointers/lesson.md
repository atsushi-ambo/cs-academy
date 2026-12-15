# Pointers

## Why

Pointers are how C shares data without copying, mutates caller state, builds linked data structures, and walks raw memory buffers.

## Diagram

```text
Address   Variable   Value
1000      x          42
1008      p (&x)     1000   ---> points to x

*p reads 42; *p = 99 changes x to 99.
```

## Example

```c
#include <stdio.h>

void swap(int *a, int *b) {
    int tmp = *a;
    *a = *b;
    *b = tmp;
}

int main(void) {
    int x = 10, y = 20;
    swap(&x, &y);
    printf("x=%d y=%d\n", x, y);
    return 0;
}
```

## Common mistakes

- Dereferencing a `NULL` or uninitialized pointer (causes a segmentation fault).
- Forgetting that `p + 1` adds `sizeof(*p)` bytes, not 1 byte.
- Confusing `p` (the address) with `*p` (the value stored at that address).

## Real-world use

Every C API—from `read()` and `memcpy()` to database engines and kernels—passes pointers to buffers and structs instead of copying large payloads.

## Summary

A pointer stores a memory address; `&` takes an address, `*` dereferences it, and pointer arithmetic scales by the pointed-to element size.
