# At home: inspect compiler-generated assembly

Save `add.c`:

```c
int add_pair(int a, int b) {
    return a + b;
}
```

Generate assembly with optimization enabled:

```sh
cc -O2 -S add.c -o add.s
cat add.s
```

- [ ] Locate the `add_pair` label in `add.s`.
- [ ] Identify the single `add` (ARM64) or `lea`/`add` (x86-64) instruction and the `ret` instruction.
- [ ] Compare with `cc -O0 -S add.c -o add_unopt.s` to see how unoptimized code spills to the stack.
