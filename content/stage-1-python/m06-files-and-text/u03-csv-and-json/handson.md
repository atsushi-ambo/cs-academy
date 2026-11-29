# Hands-on

Save the sample as `stock_roundtrip.py` in a scratch directory. Run `python3 stock_roundtrip.py`.

```python
import csv
import json
from io import StringIO

with StringIO(newline="") as output:
    writer = csv.writer(output)
    writer.writerow(["item", "qty"])
    writer.writerow(["tray, square", 4])
    csv_text = output.getvalue()

with StringIO(csv_text, newline="") as source:
    for row in csv.DictReader(source):
        row["qty"] = int(row["qty"])
        text = json.dumps(row)
        print(text)
        print(json.loads(text)["qty"] == 4)
```

Expected output

```text
{"item": "tray, square", "qty": 4}
True
```

Remove the line that converts qty to an integer. The JSON now shows `"qty": "4"` and the check prints `False`. Restore the conversion and run again.

- [ ] I saw the comma stay in the item name.
- [ ] I saw how conversion changes the JSON type.
- [ ] If I keep the script in my practice repo, I can commit it as a record of the experiment.
