# At home: catch a heap bug with AddressSanitizer

Save `heap.c`:

```c
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *p = malloc(sizeof(int));
    if (p == NULL) return 1;
    *p = 42;
    free(p);
    /* Bug: use-after-free! Move printf above free(p) to fix. */
    printf("%d\n", *p);
    return 0;
}
```

Compile with AddressSanitizer and run:

```sh
cc -Wall -Wextra -g -fsanitize=address heap.c -o heap
./heap
```

- [ ] Observe the `heap-use-after-free` report from AddressSanitizer.
- [ ] Move `printf("%d\n", *p);` above `free(p);` and add `p = NULL;`.
- [ ] Recompile and verify `./heap` prints `42` and exits with status `0`.
