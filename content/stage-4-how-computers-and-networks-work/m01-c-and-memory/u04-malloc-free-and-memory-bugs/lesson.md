# malloc, free, and memory bugs

## Why

Dynamic memory lets C programs handle data whose size is unknown at compile time. Because C has no garbage collector, you own the lifetime of every heap block—and must avoid leaks, use-after-free, and double-free bugs.

## Diagram

```text
malloc(64)  --->  [ LIVE block @ 0x1000 ]
                        |
                   free(0x1000)
                        v
                  [ FREED block ]  <--- dereferencing now = use-after-free!
                        |
                   free(0x1000)    <--- freeing again = double-free!
```

## Example

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *nums = malloc(3 * sizeof(int));
    if (nums == NULL) {
        return 1;
    }
    nums[0] = 10; nums[1] = 20; nums[2] = 30;
    printf("%d\n", nums[0] + nums[1] + nums[2]);
    free(nums);
    nums = NULL;
    return 0;
}
```

## Common mistakes

- Forgetting to check `if (ptr == NULL)` after `malloc`.
- Calling `free(ptr)` and still reading `*ptr` (use-after-free).
- Returning early from an error path without freeing earlier allocations (memory leak).

## Real-world use

Systems programmers run tests under AddressSanitizer (`-fsanitize=address`) and Valgrind in CI so memory bugs fail fast before shipping.

## Summary

Pair every `malloc` with exactly one `free`, set freed pointers to `NULL`, and use sanitizers to verify heap safety.
