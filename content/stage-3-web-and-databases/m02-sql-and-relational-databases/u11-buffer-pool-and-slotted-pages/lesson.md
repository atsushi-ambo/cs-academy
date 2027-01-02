# Database Storage Internals: Slotted Pages and Buffer Pool Eviction (CMU 15-445)

SQLクエリを実行するとき、データベースエンジンは行（**tuple**）をそのままテキストファイルに書き並べているわけではありません。OSやストレージとのやり取りを効率化するため、ディスクを固定長ブロック（**page**、通常 4 KiB〜16 KiB）に区切り、メモリ上の **buffer pool**（固定長 **frame** の配列）にキャッシュしながら読み書きします。

本ユニットでは、CMU 15-445（Database Systems）のストレージ層の中核となる3つの仕組みを、Pythonでゼロからシミュレートして理解します。

1. **Slotted Page（スロットページ）**：可変長レコードを固定長ページに詰めるレイアウト
2. **CLOCK Replacer（セカンドチャンス法）**：1ビットの **reference bit** と **clock hand** で近似LRUを実現する置換器
3. **LRU-K Eviction**：**backward k-distance** を使い **sequential flooding** を防ぐ置換アルゴリズム

---

## 1. Slotted Page：可変長データを固定長ページに詰める

テーブルの1行（**tuple**）は `VARCHAR` や `TEXT` を含むため長さがバラバラです。もしレコードを先頭からただ並べるだけだと、途中の行を削除・更新したときに穴が開いたり、外部から指していた行番号（Record ID）がずれて壊れたりします。

そこで多くのDBMS（PostgreSQLのヒープページやCMU BusTubなど）は **slotted page** 構造を使います。

```text
+-------------------------------------------------------------------+
| Page Header (header_size bytes)                                   |
|  - slot count, free-space pointers, checksum, page LSN ...        |
+-------------------------------+-----------------------------------+
| Slot 0 | Slot 1 | Slot 2 | -> |        Free Space (空き領域)       |
+-------------------------------+-------------------+---------------+
                                | <- Tuple 2 bytes  | Tuple 1 | T0  |
                                +-------------------+---------+-----+
   slot array は先頭から右へ成長           実データは末尾から左へ成長
```

### 容量の計算ルール

- ページ全体のサイズ：`page_size` バイト
- **page header** のサイズ：`header_size` バイト（演習のデフォルトは `8`）
- 実際に使える領域：`usable = page_size - header_size`
- 1つのスロットエントリ：**offset（開始位置）と length（長さ）** を表す `slot_size` バイト（デフォルト `4`）
- 長さ `length` のレコード1件の消費バイト数：`cost = slot_size + length`

### 逐次パッキングの具体例

`page_size = 40`, `header_size = 8`, `slot_size = 4` の場合、`usable = 32` バイトです。レコード `[10, 8, 12]` を先頭から順に詰めてみます。

| レコード長 | `cost = 4 + length` | 現在の `free_bytes` | 判定 | 配置後の状態 |
| ---: | ---: | ---: | --- | --- |
| 10 | 14 | 32 | 入る | Page 0: count=1, free=18 |
| 8 | 12 | 18 | 入る | Page 0: count=2, free=6 |
| 12 | 16 | 6 | 入らない→新ページ | Page 1: count=1, free=16 |

結果は `[{"count": 2, "free_bytes": 6}, {"count": 1, "free_bytes": 16}]` になります。また、1件だけで `slot_size + length > usable`（この例では `length > 28`）となるレコードは、空のページにすら収まらないため `ValueError` を送出します。

---

## 2. Buffer Pool と CLOCK Replacer（セカンドチャンス法）

ディスクI/Oはメモリ読み書きの数百〜数万倍遅いため、DBMSは **buffer pool** という固定長の **frame** 配列をメモリ上に確保します。

```text
  Query -> Buffer Pool Manager
               |
               +-- hit  -> frame上のページをそのまま返し ref = 1
               +-- miss -> page fault!
                             |-- 空き frame あり -> そこへ読込 (ref = 1)
                             +-- 満杯 -> Replacer が犠牲ページを選び追い出す
```

### CLOCK アルゴリズムの動き

完全なLRUはアクセスのたびに双方向連結リストを更新するためロック競合が増えます。**CLOCK** は各フレームに **reference bit**（`0` または `1`）を1つ持たせ、円周上を回る **clock hand**（針）だけでLRUを近似します。

```text
         [Frame 0: P1 (ref=1)]  <-- hand = 0
            /             \
           /               \
[Frame 2: P3 (ref=1)] --- [Frame 1: P2 (ref=1)]
```

本ユニットで扱う決定論的な手順：

1. `capacity <= 0` なら即座に `[]` を返す。
2. 要求されたページがフレームにあれば **hit**。そのフレームの `ref` を `1` にする（`hand` は動かさない）。
3. **miss** かつ空きフレーム（`None`）があれば、インデックス `0` 側から最初の空き枠に `(page_id, 1)` を入れる（`hand` は動かさない）。
4. **miss** かつ満杯なら、`hand` から円周状に走査する：
   - `ref == 1` なら「もう一度チャンス（second chance）」を与えて `ref = 0` に落とし、`hand = (hand + 1) % capacity` と進める。
   - `ref == 0` ならそのフレームのページを追い出し（evict）、新ページを `(page_id, 1)` として置き、`hand = (hand + 1) % capacity` と進めて終了する。

### 実際の現場とのつながり

PostgreSQL のバッファマネージャの標準置換ポリシー（Clock-sweep）は、まさにこの CLOCK を拡張した `usage_count` カウンタを使っています。1回のスキャンで針を回すだけなので、スレッド間の競合を抑えやすいのが大きな利点です。

---

## 3. Sequential Flooding と LRU-K

単純なLRUにも弱点があります。それが **sequential flooding** です。

たとえば、B+Tree のルートページ（`P_idx`）が毎秒のように読まれている状況で、バックグラウンドの全件スキャン（`SELECT COUNT(*) FROM logs;`）が100枚の冷たいページ（`S1, S2, ..., S100`）を1回ずつ読み込んだとしましょう。LRUは「直近に使われたページほど大事」と思い込むため、たった1回しか読まれない `S1..S100` を残すために、超重要な `P_idx` を追い出してしまいます。

### Backward k-distance（後方k距離）

CMU 15-445（およびBusTubの課題）が採用している **LRU-K** は、「最後の1回」ではなく **過去k回目のアクセス時刻** を見ます。

- あるページの **backward k-distance** = 現在時刻 − 過去k回目のアクセス時刻。
- 過去アクセス回数が `k` 回未満のページは、比較しやすくするため距離を **`float("inf")`（無限大）** とみなします。
- 追い出し対象を選ぶルール：
  1. 距離 `inf`（`< k` 回しか見ていないページ）を優先的に追い出す。
  2. `inf` 同士のタイブレーク：**最初のアクセス時刻が最も古いページ** を追い出す。
  3. すべて `k` 回以上アクセス済みなら、**k番目に新しいアクセス時刻が最も小さい（＝後方k距離が最大の）ページ** を追い出す。

```python
# Pythonでの追い出しキー（minを取る）
def evict_key(page):
    ts = history[page]
    if len(ts) < k:
        return (0, ts[0])   # inf 扱い: 古い初回アクセスほど先に追い出す
    return (1, ts[-k])     # 有限距離: 小さいk回目時刻ほど距離が大きい
```

タプルの第1要素が `0`（無限大）と `1`（有限）になっているおかげで、`min()` 一発で「`< k` 回の冷たいページを優先し、次に後方k距離が最大のページを選ぶ」というルールを誤りなく表現できます。

---

## 4. よくある落とし穴

1. **スロットサイズの数え忘れ**：レコード長 `length` だけを引くと、`slot_size` バイトぶんページがあふれてしまいます。常に `cost = slot_size + length` を使いましょう。
2. **CLOCK の hit で針を進めてしまう**：hit したときに動かすのはそのフレームの `ref = 1` だけです。`hand` は追い出し走査のときだけ進めます。
3. **LRU-K で `ts[-1]` を参照してしまう**：`ts[-1]` は直近1回目（ただのLRU-1）です。必ず `ts[-k]` を見ます。
4. **追い出し前に新ページの履歴を足してしまう**：新しいページ自体はまだフレームに入っていないため、追い出し候補は必ず現在フレーム内のページだけに限定します。

## ポイント要約（日本語）

- **slotted page** は固定長ページ内でヘッダー・スロット配列・可変長タプルを両端から伸ばし、1レコードにつき `slot_size + length` バイトを消費する。
- **buffer pool** の **CLOCK** 置換器は `ref` ビットを `1 -> 0` に落としながら巡回し、`0` を見つけた枠を追い出して針を1つ進める。
- **LRU-K** は **backward k-distance** を用いることで、1回きりのスキャンページ（距離 `inf`）を先に追い出し、**sequential flooding** からホットなページを守る。
