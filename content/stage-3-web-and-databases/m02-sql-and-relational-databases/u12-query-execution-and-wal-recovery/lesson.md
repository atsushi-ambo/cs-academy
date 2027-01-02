# Query Execution Engines and WAL Crash Recovery (CMU 15-445)

SQLで `SELECT * FROM a JOIN b ON a.id = b.a_id` と書くと、データベースは裏側で**物理実行演算子**（ハッシュ結合やソートマージ結合）を選んで結果を組み立てます。そして `COMMIT` した瞬間に電源が落ちてもデータを失わないよう、**Write-Ahead Log（WAL）** を使ってクラッシュから回復します。

本ユニットでは、CMU 15-445（Database Systems）の実行エンジン層とリカバリ層を象徴する3つのアルゴリズムをPythonで実装して体得します。

1. **Hash Join（ハッシュ結合）**：build phase と probe phase の2段階で高速に等価結合（**equi-join**）する
2. **Sort-Merge Join（ソートマージ結合）**：整列済み列を2本のポインタで走査し、**duplicate key** も漏れなく結合する
3. **WAL Crash Recovery**：ARIES の考え方に基づき、**redo phase**（順方向）→ **undo phase**（逆方向）で最終状態を復元する

---

## 1. Hash Join：Build と Probe の2段階結合

入れ子ループ結合（Nested Loop Join）は左テーブル `N` 行 × 右テーブル `M` 行で `O(N * M)` の比較が必要になります。**hash join** は等価結合（`left[k] == right[k]`）に特化することで、平均 `O(N + M)` で結合を完了させます。

```text
  left_rows  ---> [ Build Phase ] ---> hash table: { key: [left_row, ...] }
                                              ^
                                              | lookup r[right_key]
  right_rows ---> [ Probe Phase ] ------------+---> [{**l, **r}, ...]
```

### 実装の重要ポイント

- **重複キーをバケットに保持する**：`table[key] = row` としてしまうと、左テーブルの同じキーの行が上書きされて消えてしまいます。必ずリスト `table.setdefault(key, []).append(row)` に入れます。
- **順序とキーの上書き**：外側のループを `right_rows`、内側をそのキーの左バケットにすることで、プローブ順とバケット順が保たれます。辞書のマージ `{**l, **r}` では、両方に存在するキーは右側の値（`r`）が優先されます。

### 現場とのつながり

PostgreSQL の `Hash Join` や DuckDB の並列ハッシュ結合は、小さい方の入力をビルド側に選び、メモリに収まらなくなるとパーティション分割（Grace Hash Join）してディスクに逃がしながら同じ build/probe 構造で処理します。

---

## 2. Sort-Merge Join：2本のポインタと重複キーの罠

両テーブルがすでにインデックスや `ORDER BY` でソートされている場合、あるいは結果自体をソートしたい場合は **sort-merge join** が有力です。

```text
  left (sorted) : [(1, 'a'), (2, 'b'), (2, 'c'), (4, 'd')]
                              ^ i (run of key=2: 'b', 'c')
  right (sorted): [(2, 10),  (2, 20),  (3, 30),  (4, 40)]
                              ^ j (run of key=2: 10, 20)

  key=2 の全組み合わせ (直積):
    (2, 'b', 10), (2, 'b', 20), (2, 'c', 10), (2, 'c', 20)
```

### なぜ単純な `i += 1; j += 1` では壊れるのか

もし `left[i][0] == right[j][0]` のときに両ポインタを1つずつ進めるだけだと、重複キーの2行目以降や相手側の別行を取りこぼします。正しいアルゴリズムは、キーが一致したら：

1. 左側で同じキーが続く末尾 `i_end` まで進める。
2. 右側で同じキーが続く末尾 `j_end` まで進める。
3. スライス `left[i:i_end]` と `right[j:j_end]` の**すべての組み合わせ**を出力する。
4. `i = i_end`、`j = j_end` として次へ進む。

本ユニットでは入力が未整列でも動くように内部でキーによる安定ソートを行い、最終出力を `(key, left_val, right_val)` 順に揃えて返します。

---

## 3. Write-Ahead Log (WAL) と ARIES 風クラッシュ回復

データベースは性能のために変更済みページをしばらくメモリに置きます。もし `COMMIT` 直後に電源が落ちたり、未コミット取引（**active transaction**）の途中結果がディスクに書き出されていたりすると、メモリだけでは整合性を取り戻せません。

そこで **Write-Ahead Log (WAL)** のルールを守ります。

> データページ本体をディスクへ書き込む**前に**、必ずその変更内容（**before-image** と **after-image**）を追記専用ログへ永続化する。

```text
  ログ例:
    [0] BEGIN  tx=1
    [1] UPDATE tx=1  key='a'  before=None  after=10
    [2] COMMIT tx=1                                   <-- 確定済み
    [3] BEGIN  tx=2
    [4] UPDATE tx=2  key='a'  before=10    after=20   <-- 未コミット
    [5] UPDATE tx=2  key='b'  before=None  after=99   <-- 未コミット
    --- CRASH! ---

  Redo (0 -> 5 順方向):
    a: 10 -> 20,  b: 99

  Undo (5 -> 0 逆方向, committed={1}):
    tx=2 の [5] b を before=None に戻す -> キー 'b' を削除!
    tx=2 の [4] a を before=10   に戻す -> a=10
  最終状態: {'a': 10}
```

### 2つのフェーズが必要な理由

1. **Redo phase（順方向リプレイ）**：クラッシュ直前までにログへ書かれたすべての `"UPDATE"` を先頭から順に再生します。`after` が `None` なら削除です。これにより、コミット済みだがまだデータページに届いていなかった変更も確実に反映されます。
2. **Undo phase（逆方向ロールバック）**：`"COMMIT"` レコードを持たないトランザクション（実行中のまま落ちたものと、`"ABORT"` 済みのものの両方）を特定し、ログの**末尾から先頭へ**さかのぼって各 `"UPDATE"` を `before` に戻します。`before` が `None` ならキーごと削除（`state.pop(key, None)`）します。

### 逆順にUndoしなければいけない決定的な理由

同じトランザクションが同じキーを2回更新した場合（`10 -> 20` のあと `20 -> 30`）：
- **順方向**に戻すと：まず `10` を入れ、次に `20` で上書きしてしまう（壊れる！）。
- **逆方向**に戻すと：まず `20` に戻し、次に最初の `before-image` である `10` に戻る（正しい！）。

SQLite の WAL モードや PostgreSQL の WAL リプレイも、内部構造はより高度（チェックポイントやLSN、CLRなど）ですが、「まず Redo でクラッシュ時点の歴史を再構築し、次に未完了の取引を逆順に Undo する」という骨格は同じです。

---

## 4. よくある落とし穴

1. **ハッシュ表が1行しか持てない**：`table[key] = row` だと重複キーが消えます。必ずリストにためましょう。
2. **ソートマージ結合で重複キーの直積を落とす**：同じキーが左右に `p` 件と `q` 件あるなら、出力は `p * q` 件です。
3. **ABORT された取引を Undo し忘れる**：`committed` 判定は `rec["type"] == "COMMIT"` だけにします。`ABORT` はコミットされていないので Undo 対象です。
4. **`before: None` を `state[key] = None` で残してしまう**：更新前に存在しなかったキーを戻すときは、必ず `state.pop(key, None)` で削除します。

## ポイント要約（日本語）

- **hash join** は左入力をキーごとのリスト（バケット）に格納し、右入力で検索して `{**l, **r}` を出力する（重複キーは右側が優先）。
- **sort-merge join** は両入力をキー順に整列し、一致時は両側の同一キー区間どうしの直積をすべて出力する。
- **WAL** クラッシュ回復は **redo phase**（全UPDATEを順方向再生）→ **undo phase**（未COMMIT取引のUPDATEを逆方向復元）の2段構成で行い、`None` へ戻ったキーは削除する。
