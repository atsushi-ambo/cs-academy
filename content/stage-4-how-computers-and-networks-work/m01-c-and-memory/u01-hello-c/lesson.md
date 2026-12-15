# Hello, C: compiling and running

## Why

C gives you direct control over memory and hardware, and it is the language of operating systems and runtimes (including CPython). Understanding how source files become executables explains compiler errors, linker errors, and how the OS launches programs.

## Diagram

```text
hello.c
  |  preprocessor (#include, #define)
  v
hello.i
  |  compiler (syntax, types -> machine code)
  v
hello.o  +  libc
  |  linker (resolve symbols)
  v
./hello  (executable)
```

## Example

```c
#include <stdio.h>

int main(int argc, char *argv[]) {
    if (argc < 2) {
        printf("usage: %s <name>\n", argv[0]);
        return 1;
    }
    printf("Hello, %s!\n", argv[1]);
    return 0;
}
```

Compile and run:

```sh
cc -Wall -Wextra hello.c -o hello
./hello Ada
echo $?
```

## Common mistakes

- Forgetting `#include <stdio.h>` causes implicit declaration warnings or errors.
- Confusing a linker error (`undefined reference`) with a syntax error: the file compiled, but a library or object file was not linked.
- Treating `argv[0]` as the first user argument; `argv[0]` is the program name.

## Real-world use

Build tools (`make`, `cmake`, `cargo`) orchestrate these exact stages so only modified `.c` files are recompiled before linking.

## Summary

C builds run through preprocessing, compilation, and linking to produce a native executable. `main` receives `argc`/`argv` and returns an integer exit code to the OS.
