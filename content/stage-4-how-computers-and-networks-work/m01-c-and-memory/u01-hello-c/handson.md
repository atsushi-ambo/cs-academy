# At home: compile and run a C program

Create a temporary folder and save `hello.c`:

```c
#include <stdio.h>

int main(int argc, char *argv[]) {
    if (argc < 2) {
        printf("usage: %s <name>\n", argv[0]);
        return 2;
    }
    printf("Hello, %s! (argc=%d)\n", argv[1], argc);
    return 0;
}
```

Compile with warnings enabled:

```sh
cc -Wall -Wextra hello.c -o hello
```

Run with and without an argument and check `$?`:

```sh
./hello
echo "exit=$?"
./hello Ada
echo "exit=$?"
```

- [ ] Observe `exit=2` when no argument is passed.
- [ ] Observe `Hello, Ada! (argc=2)` and `exit=0` when passing `Ada`.
- [ ] Run `cc -E hello.c | tail -n 20` to inspect preprocessor output.
