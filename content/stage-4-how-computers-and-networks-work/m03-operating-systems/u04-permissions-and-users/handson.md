# At home: inspect id, umask, and chmod

Run these commands in a temporary directory:

```sh
id
umask
touch demo.txt
ls -l demo.txt
chmod 600 demo.txt
ls -l demo.txt
rm demo.txt
```

- [ ] Note your `uid`, `gid`, and `umask` (commonly `0022`).
- [ ] Confirm `demo.txt` starts as `-rw-r--r--` (`0666 & ~0022 = 0644`).
- [ ] Confirm `chmod 600 demo.txt` changes it to `-rw-------`.
