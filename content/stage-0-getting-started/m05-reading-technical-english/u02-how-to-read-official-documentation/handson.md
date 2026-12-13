# Home terminal lab

Read Python's built-in documentation offline from the terminal using `pydoc` / `help()`.

```sh
python3 -c 'help(str.split)'
python3 -c 'help(dict.get)'
python3 -c 'help(list.sort)'
```

- Notice that `str.split(self, /, sep=None, maxsplit=-1)` shows both `sep` and `maxsplit` have default values.
- Notice that `list.sort` says `Sort the list in ascending order and return None` — it has an in-place **side effect** and returns `None`.

Check that you can spot the default value of `dict.get` and the return value of `list.sort`.
