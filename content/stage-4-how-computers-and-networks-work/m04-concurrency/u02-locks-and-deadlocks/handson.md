# At home: run lock-ordered concurrent transfers

Run this Python script in your terminal to test 500 opposite-direction transfers across two threads:

```sh
python3 -c '
import threading
locks = {1: threading.Lock(), 2: threading.Lock()}
bal = {1: 1000, 2: 1000}
def move(src, dst, n):
    first, second = (src, dst) if src < dst else (dst, src)
    for _ in range(n):
        with locks[first]:
            with locks[second]:
                bal[src] -= 1
                bal[dst] += 1
t1 = threading.Thread(target=move, args=(1, 2, 500))
t2 = threading.Thread(target=move, args=(2, 1, 500))
t1.start(); t2.start(); t1.join(); t2.join()
print("balances:", bal, "total:", bal[1] + bal[2])
'
```

- [ ] Confirm the script finishes immediately without hanging and prints `total: 2000`.
- [ ] Explain why sorting `(src, dst)` into `(first, second)` prevents deadlock.
- [ ] Explain why `with locks[first]:` is safer than calling `acquire()` and `release()` manually.
