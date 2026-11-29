def read_quantities(text):
    import csv
    from io import StringIO

    quantities = []
    with StringIO(text, newline="") as file:
        for row in csv.DictReader(file):
            quantities.append(int(row["qty"]))
    return quantities


def write_stock_csv(rows):
    import csv
    from io import StringIO

    with StringIO(newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["item", "qty"])
        for row in rows:
            writer.writerow(row)
        return file.getvalue()


def inventory_to_json(source, target):
    import csv
    import json

    if target.exists() and source.samefile(target):
        raise ValueError("source and target refer to the same file")

    inventory = []
    with source.open("r", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            inventory.append({"item": row["item"], "qty": int(row["qty"])})
    target.write_text(json.dumps(inventory, ensure_ascii=False), encoding="utf-8")
