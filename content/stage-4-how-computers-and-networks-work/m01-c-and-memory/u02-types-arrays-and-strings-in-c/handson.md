# At home: inspect sizeof and C strings

Save `sizes.c`:

```c
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    uint8_t x = 255;
    x += 1;
    int32_t arr[4] = {1, 2, 3, 4};
    char s[] = "hi";
    printf("wrapped=%u sizeof(arr)=%zu sizeof(s)=%zu strlen(s)=%zu\n",
           x, sizeof(arr), sizeof(s), strlen(s));
    return 0;
}
```

Compile and run:

```sh
cc -Wall -Wextra sizes.c -o sizes && ./sizes
```

- [ ] Verify `wrapped=0` from `uint8_t` wraparound.
- [ ] Verify `sizeof(arr)=16` (4 elements x 4 bytes).
- [ ] Explain why `sizeof(s)` is `3` while `strlen(s)` is `2`.
