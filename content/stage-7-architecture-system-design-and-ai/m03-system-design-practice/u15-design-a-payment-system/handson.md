# Hands-on · compare float vs Decimal and audit a ledger

This is optional. Run Python 3 in your terminal to see the `1.15` float bug and verify a double-entry ledger.

```sh
python3 -c '
from decimal import Decimal
print("float bug:", int(float("1.15") * 100))
print("Decimal exact:", int(Decimal("1.15") * 100))
ledger = [
    {"tx": "pay-1", "acct": "buyer", "cents": -1999},
    {"tx": "pay-1", "acct": "merchant", "cents": 1900},
    {"tx": "pay-1", "acct": "platform_fee", "cents": 99},
]
print("ledger_sum:", sum(e["cents"] for e in ledger))
'
```

Expect `float bug: 114`, `Decimal exact: 115`, and `ledger_sum: 0`.

- [ ] Run the snippet and see how a 3-way split (buyer, merchant, platform fee) still sums to `0`.
- [ ] Change `platform_fee` to `98` and notice the audit sum immediately catches the 1-cent leak.
