# At home: observe a real Python thread race

Run this short Python script in your terminal:

```sh
python3 -c '
import threading, time
balance = 100
def withdraw():
    global balance
    if balance >= 80:
        time.sleep(0.01)
        balance -= 80
t1, t2 = threading.Thread(target=withdraw), threading.Thread(target=withdraw)
t1.start(); t2.start(); t1.join(); t2.join()
print("final balance:", balance)
'
```

- [ ] Observe `final balance: -60` from the check-then-act race.
- [ ] Explain why both threads passed `if balance >= 80` before either subtracted `80`.
- [ ] Re-run with a `threading.Lock()` around the check-and-subtract block and confirm `final balance: 20`.
