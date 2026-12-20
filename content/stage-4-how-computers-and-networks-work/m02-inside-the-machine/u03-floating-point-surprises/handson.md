# Hands-on: Probe IEEE 754 floats, `Decimal`, and `NaN`

Run these experiments with `python3 -c` in your terminal to inspect binary floating-point rounding, tolerance comparisons, `Decimal`, and special float values.

## 1. See binary representation error and `math.isclose`

Inspect the true stored values of `0.1`, `0.2`, and `0.1 + 0.2`:

```sh
python3 -c '
import math
print("0.1       =", format(0.1, ".20f"))
print("0.2       =", format(0.2, ".20f"))
print("0.1 + 0.2 =", repr(0.1 + 0.2))
print("== 0.3    :", 0.1 + 0.2 == 0.3)
print("isclose   :", math.isclose(0.1 + 0.2, 0.3))
'
```

Expected output:

```text
0.1       = 0.10000000000000000555
0.2       = 0.20000000000000001110
0.1 + 0.2 = 0.30000000000000004
== 0.3    : False
isclose   : True
```

## 2. Money: integer cents (`round` vs `int`) and `Decimal`

Compare `Decimal` from text vs `Decimal` from a float, and `int()` truncation vs `round()`:

```sh
python3 -c '
from decimal import Decimal
print("Decimal(\"0.1\") + Decimal(\"0.2\") =", Decimal("0.1") + Decimal("0.2"))
print("Decimal(0.1)  =", Decimal(0.1))
print("19.99 * 100   =", repr(19.99 * 100))
print("int(...)      =", int(19.99 * 100))
print("round(...)    =", round(19.99 * 100))
'
```

Expected output:

```text
Decimal("0.1") + Decimal("0.2") = 0.3
Decimal(0.1)  = 0.1000000000000000055511151231257827021181583404541015625
19.99 * 100   = 1998.9999999999998
int(...)      = 1998
round(...)    = 1999
```

## 3. Edge-case experiments: `abs_tol`, `nan`, and `2 ** 53`

Test zero comparison, `nan` equality, and the `2 ** 53` exact-integer ceiling:

```sh
python3 -c '
import math
print("isclose(1e-12, 0.0) default :", math.isclose(1e-12, 0.0))
print("isclose(1e-12, 0.0, abs_tol):", math.isclose(1e-12, 0.0, abs_tol=1e-9))

nan = float("nan")
inf = float("inf")
print("nan == nan:", nan == nan, "| isnan:", math.isnan(nan))
print("inf > 1e300:", inf > 1e300)

big = 2 ** 53
print("float(2**53) == float(2**53 + 1):", float(big) == float(big + 1))
'
```

Expected output:

```text
isclose(1e-12, 0.0) default : False
isclose(1e-12, 0.0, abs_tol): True
nan == nan: False | isnan: True
inf > 1e300: True
float(2**53) == float(2**53 + 1): True
```

## セルフチェック（日本語）

- [ ] `0.1` が2進数では循環小数になり、丸め誤差が蓄積して `0.1 + 0.2 == 0.3` が `False` になることを確認した。
- [ ] 金額計算では `Decimal("0.1")` のように**文字列**から作るか、整数セント（`round()` で変換）を使う理由を説明できる。
- [ ] `0.0` 付近の比較では `math.isclose` に `abs_tol` が必要な理由を確認した。
- [ ] `nan == nan` が `False` になること、および `2 ** 53` を超える整数は `float` にすると 1 の差が失われることを確かめた。
