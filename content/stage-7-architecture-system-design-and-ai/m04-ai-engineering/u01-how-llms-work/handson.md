# Hands-on · inspect a real tokenizer

This is optional. Use Python 3 on your computer. In a new scratch folder, set up a local environment.
The install and first use of the encoding may need internet access. The text below is synthetic.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install tiktoken
```

Save this as `count_demo.py` in that folder. An **encoding** is the rule for turning text into token IDs.

```python
import tiktoken

encoding = tiktoken.get_encoding("o200k_base")
text = "rock  slide"
tokens = encoding.encode(text)
print(encoding.decode(tokens) == text)
print(" ".join(text.split()) == text)
```

```sh
.venv/bin/python count_demo.py
```

Expect `True` then `False`, each on its own line. The real encoding preserves both spaces.
Print `tokens` to inspect the IDs. Then use one space. The second check should become `True`.
Replace the demo text with another made-up log. Compare `len(tokens)` with `len(text.split())`.
These token IDs cover the plain text. A model request may also use tokens for message structure.

- [ ] Compare both checks with the expected output.
- [ ] Explain why the toy split-and-join loses a space.
- [ ] Save the scratch script as evidence if keeping a learning log.
