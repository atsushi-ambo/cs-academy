# CSV and JSON

## Why change formats?

A stock sheet is a table. A JSON report can keep each stock row as a named set of values.

## From rows to JSON

```text
CSV header and rows -> DictReader -> list of dicts -> json.dumps -> JSON
```

Text description. The CSV header supplies the keys. You pick the Python types before writing the JSON.

## Example

```python
import csv
import json
from io import StringIO

with StringIO('item,qty\n"nut, brass",02\n', newline="") as file:
    items = []
    for row in csv.DictReader(file):
        items.append({"item": row["item"], "qty": int(row["qty"])})
    print(json.dumps(items))
```

Expected output

```text
[{"item": "nut, brass", "qty": 2}]
```

## Common mistakes

Splitting on commas breaks quoted names. Use a CSV reader.
A quantity stays text until you convert it. JSON arrays load as lists, even if you encoded a tuple.

## At work

A stock report can move from a spreadsheet to a dashboard.
Use named columns so a change in column order keeps the fields correct.
Check whether an existing target and the source point to the same file before exporting.

## Summary

Use a reader or writer to handle CSV rules. Use loads to read JSON and dumps to write it.
