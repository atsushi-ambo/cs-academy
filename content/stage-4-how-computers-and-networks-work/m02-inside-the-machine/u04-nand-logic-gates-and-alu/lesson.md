# From NAND to ALU: Boolean Logic Gates and Binary Adders (Nand2Tetris / Berkeley CS 61C)

コンピュータの内部には小さな計算係が住んでいるわけではなく、あるのは `0` と `1` の電圧を切り替える膨大なスイッチ（トランジスタ）だけです。**Nand2Tetris** と **UC Berkeley CS 61C** が教えてくれる最も美しい事実のひとつは、たった1種類の部品 **NAND gate** から、足し算器そして CPU の心臓部 **ALU**（Arithmetic Logic Unit）まで一直線に組み上げられることです。

本ユニットでは次の3つの抽象化レイヤーを順番に作ります。

1. **NAND ゲートのみで作る論理ゲート群**（`NOT`, `AND`, `OR`, `XOR`）
2. **Half Adder → Full Adder → Ripple-Carry Adder**（MSB-first ビット列の加算器）
3. **8ビット ALU**（加減算・論理演算＋ `zero` / `negative` フラグ）

---

## 1. なぜ NAND だけで全部作れるのか（Functional Completeness）

**NAND gate** は「入力が両方とも `1` のときだけ `0`、それ以外は `1`」を返す単純な素子です。

| `a` | `b` | `NAND(a, b)` | `NOT(a)` | `AND(a, b)` | `OR(a, b)` | `XOR(a, b)` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| 0 | 1 | 1 | 1 | 0 | 1 | 1 |
| 1 | 0 | 1 | 0 | 0 | 1 | 1 |
| 1 | 1 | 0 | 0 | 1 | 1 | 0 |

このたった1つの **truth table** が **functional completeness**（機能的完全性）を持つため、他のゲートはすべて NAND の配線だけで実現できます。

- **`NOT(a)`**：同じ入力を2本とも入れる → `nand(a, a)`
- **`AND(a, b)`**：`NAND` の結果を `NOT` する → `nand(nand(a, b), nand(a, b))`
- **`OR(a, b)`**：ド・モルガンの法則 `NOT((NOT a) AND (NOT b))` → `nand(nand(a, a), nand(b, b))`
- **`XOR(a, b)`**：`t = nand(a, b)` を再利用して **`nand(nand(a, t), nand(b, t))`**（わずか4ゲート！）

```text
          +------+
  a --+---|      |
      |   | NAND |---+--- t = nand(a, b)
  b --+---|      |   |
          +------+   |    +------+
  a -----------------+----| NAND |--- u
                          +------+    \  +------+
  b -----------------+----| NAND |-----|-| NAND |--- a XOR b
                     +----|      |    /  +------+
                          +------+   v
```

### 現実の半導体とのつながり

実際のフラッシュメモリ（NAND型SSD）やASIC設計でも、NANDゲートはCMOSトランジスタの直列・並列配置が素直で面積効率・速度に優れるため、基本セルとして広く使われています。

---

## 2. Half Adder から Ripple-Carry Adder へ

論理ゲートが手に入ったら、いよいよ2進数の足し算です。

### Half Adder（半加算器）と Full Adder（全加算器）

1ビット同士を足すとき、結果（`sum`）と繰り上がり（`carry`）は以下の2つの演算になります。

- **Half adder**（入力：`x`, `y`）
  - `sum = x ^ y`
  - `carry = x & y`
- **Full adder**（入力：`x`, `y`, `carry_in`）
  - 1段目の半加算器：`(s1, c1) = half_adder(x, y)`
  - 2段目の半加算器：`(s2, c2) = half_adder(s1, carry_in)`
  - 出力：`sum = s2`, `carry_out = c1 | c2`

```text
  x  ---+
        |--> [ Half Adder 1 ] --s1--+
  y  ---+          |                |--> [ Half Adder 2 ] --> sum
                   c1               |           |
  cin ------------------------------+           c2
                   |                            |
                   +----------> [ OR ] <--------+
                                  |
                                  v
                              carry_out
```

### Ripple-Carry Adder（リップルキャリー加算器）

複数ビット（例：4ビットや8ビット）の足し算では、全加算器を横一列に並べ、下位ビットの `carry_out` を隣の上位ビットの `carry_in` へ渡します。波紋（ripple）のように桁上がりが右（LSB）から左（MSB）へ伝播するため **ripple-carry adder** と呼ばれます。

```text
  MSB (index 0)                                     LSB (index n-1)
  [ FA_0 ] <--- c1 --- [ FA_1 ] <--- c2 --- ... <--- [ FA_{n-1} ] <--- 0
     |                    |                               |
   cout                sum[1]                         sum[n-1]
```

入力リストは人間が読みやすい **MSB-first**（左端が最上位ビット）ですが、**計算のループは必ず右端（`len - 1`）から左端（`0`）へ**回します。最後に結果を反転すれば MSB-first の `sum_bits` が得られます。

---

## 3. 8ビット ALU と状態フラグ（`zero`, `negative`）

**ALU** は加算器・減算器・論理演算ゲートをまとめ、命令（`op`）に応じて1つの出力とステータスフラグを返します。

本ユニットの8ビット ALU では、すべての入力と出力に **bitmask** `& 0xFF`（`0b11111111`）を適用し、ハードウェアの8本の配線（`0..255`）に閉じ込めます。

| `op` | 計算式 | 説明 |
| --- | --- | --- |
| `"ADD"` | `(x + y) & 0xFF` | 8ビット加算（オーバーフローは折り返し） |
| `"SUB"` | `(x - y) & 0xFF` | 8ビット減算（`0 - 1` は `255`） |
| `"AND"` | `x & y` | ビットごとのAND |
| `"OR"` | `x | y` | ビットごとのOR |
| `"XOR"` | `x ^ y` | ビットごとのXOR |
| `"NOT_X"` | `(~x) & 0xFF` | `x` の全8ビット反転 |

### なぜ `zero` と `negative` フラグが重要なのか

CPUの条件分岐命令（`if a == b:` や `if a < b:`）は、ALUで `a - b` を計算した直後のフラグを見てジャンプするかどうかを決めます。

- **`zero flag`**: `r == 0`（全8ビットが0 → `a == b` の判定に使える！）
- **`negative flag`**: `bool(r & 0x80)`（最上位ビットであるビット7が1 → 2の補数表現で負数を意味する！）

---

## 4. よくある落とし穴

1. **`nand_gate_suite` の中で `and` / `or` / `not` / `^` をうっかり使ってしまう**：定義したネスト関数 `nand(x, y)` だけを使って組み立てましょう。
2. **MSB-first のまま左から右に足してしまう**：キャリーが逆方向に流れて答えが壊れます。必ず右端（LSB）から走査します。
3. **Python の `~x` に `& 0xFF` を忘れる**：Python では `~0` が `-1` になるため、8ビットの `255` を得るには `(~x) & 0xFF` が必須です。
4. **`negative` フラグを `r < 0` と書いてしまう**：8ビット符号なしマスク後の値は常に `0..255` です。符号ビット判定は `bool(r & 0x80)` を使います。

## ポイント要約（日本語）

- **NAND gate** は **functional completeness** を持ち、`NOT`, `AND`, `OR`, `XOR` をすべて NAND だけで構成できる。
- **half adder** を2つ組み合わせて **full adder** を作り、右（LSB）から左（MSB）へ桁上がりを伝播させると **ripple-carry adder** になる。
- 8ビット **ALU** は出力を `& 0xFF` でマスクし、**zero flag**（`r == 0`）と **negative flag**（`bool(r & 0x80)`）を返す。
