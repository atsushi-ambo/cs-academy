# At home: print addresses and swap via pointers

Save `pointers.c`:

```c
#include <stdint.h>
#include <stdio.h>

void swap(int32_t *a, int32_t *b) {
    int32_t tmp = *a;
    *a = *b;
    *b = tmp;
}

int main(void) {
    int32_t nums[3] = {10, 20, 30};
    printf("addr0=%p addr1=%p diff=%td\n",
           (void *)&nums[0], (void *)&nums[1],
           (char *)&nums[1] - (char *)&nums[0]);
    swap(&nums[0], &nums[2]);
    printf("after swap: %d %d %d\n", nums[0], nums[1], nums[2]);
    return 0;
}
```

Compile and run:

```sh
cc -Wall -Wextra pointers.c -o pointers && ./pointers
```

- [ ] Confirm `diff=4` between consecutive `int32_t` elements.
- [ ] Confirm `after swap: 30 20 10`.
- [ ] Explain why `swap` takes `int32_t *` instead of `int32_t`.
