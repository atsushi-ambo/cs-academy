# Hands-on

Save this example as `shift_report.py` in a scratch directory. Run `python3 shift_report.py`.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    target = Path(folder) / "shift.txt"
    target.write_text("draft", encoding="utf-8")
    with TemporaryDirectory(dir=target.parent) as scratch:
        draft = Path(scratch) / "report.txt"
        draft.write_text("ready", encoding="utf-8")
        draft.replace(target)
    print(target.read_text(encoding="utf-8"))
```

Expected output

```text
ready
```

Remove the replace call and run again. The old report, `draft`, still prints.
Restore the call and check that `ready` returns. The scratch folder is cleaned up after each run.

- [ ] I can build a path and write text with a clear encoding.
- [ ] I saw that the target changes only after replace.
- [ ] If I keep this script in my practice repo, I can commit it as a record of the experiment.
