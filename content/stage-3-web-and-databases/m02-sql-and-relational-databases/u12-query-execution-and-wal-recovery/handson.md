# Terminal Lab: Hash Join, Sort-Merge Join, and WAL Recovery

このラボでは `python3` を使い、2種類の結合アルゴリズムと WAL クラッシュ回復の挙動を実際に動かして確かめます。

## Step 1: Hash Join と Sort-Merge Join を比較する

```sh
python3 - <<'EOF'
def hash_join(left_rows, right_rows, left_key, right_key):
    buckets = {}
    for row in left_rows:
        buckets.setdefault(row[left_key], []).append(row)
    result = []
    for rrow in right_rows:
        for lrow in buckets.get(rrow[right_key], []):
            result.append({**lrow, **rrow})
    return result

def sort_merge_join(left_pairs, right_pairs):
    left = sorted(left_pairs, key=lambda pair: pair[0])
    right = sorted(right_pairs, key=lambda pair: pair[0])
    i = j = 0
    out = []
    while i < len(left) and j < len(right):
        lk = left[i][0]
        rk = right[j][0]
        if lk < rk:
            i += 1
        elif lk > rk:
            j += 1
        else:
            i_end = i
            while i_end < len(left) and left[i_end][0] == lk:
                i_end += 1
            j_end = j
            while j_end < len(right) and right[j_end][0] == rk:
                j_end += 1
            for _, lv in left[i:i_end]:
                for _, rv in right[j:j_end]:
                    out.append((lk, lv, rv))
            i, j = i_end, j_end
    return sorted(out)

lrows = [{"id": 1, "name": "Ada", "tag": "L"}, {"id": 1, "name": "Grace", "tag": "L2"}]
rrows = [{"uid": 1, "score": 98, "tag": "R"}, {"uid": 2, "score": 50, "tag": "R2"}]
print("Hash join:", hash_join(lrows, rrows, "id", "uid"))
print("Sort-merge:", sort_merge_join([(2, "b"), (2, "a"), (1, "x")], [(2, 20), (2, 10)]))
EOF
```

期待される出力：

```text
Hash join: [{'id': 1, 'name': 'Ada', 'tag': 'R', 'uid': 1, 'score': 98}, {'id': 1, 'name': 'Grace', 'tag': 'R', 'uid': 1, 'score': 98}]
Sort-merge: [(2, 'a', 10), (2, 'a', 20), (2, 'b', 10), (2, 'b', 20)]
```

## Step 2: WAL Redo -> Undo 回復を動かす

```sh
python3 - <<'EOF'
def wal_recover(records):
    committed = {rec["tx"] for rec in records if rec["type"] == "COMMIT"}
    state = {}
    for rec in records:
        if rec["type"] == "UPDATE":
            if rec["after"] is None:
                state.pop(rec["key"], None)
            else:
                state[rec["key"]] = rec["after"]
    for rec in reversed(records):
        if rec["type"] == "UPDATE" and rec["tx"] not in committed:
            if rec["before"] is None:
                state.pop(rec["key"], None)
            else:
                state[rec["key"]] = rec["before"]
    return state

log = [
    {"type": "BEGIN", "tx": 1},
    {"type": "UPDATE", "tx": 1, "key": "x", "before": None, "after": 10},
    {"type": "COMMIT", "tx": 1},
    {"type": "BEGIN", "tx": 2},
    {"type": "UPDATE", "tx": 2, "key": "x", "before": 10, "after": 20},
    {"type": "UPDATE", "tx": 2, "key": "x", "before": 20, "after": 30},
    {"type": "UPDATE", "tx": 2, "key": "temp", "before": None, "after": 999},
]
print("Recovered:", wal_recover(log))
EOF
```

期待される出力：`Recovered: {'x': 10}`

## Step 3: 壊して観察する

1. Step 1 の `hash_join` で `buckets.setdefault(row[left_key], []).append(row)` を `buckets[row[left_key]] = [row]` に書き換え、`Ada` の行が静かに失われることを観察する。
2. Step 2 の `for rec in reversed(records):` から `reversed(...)` を外し、`'x'` が `10` ではなく `20` に壊れてしまうことを観察する。さらに `state.pop(rec["key"], None)` を `state[rec["key"]] = None` に変え、存在しないはずの `'temp': None` が残ることも確認する。

## チェックリスト

- [ ] `hash_join` で重複キーが保持され、`"tag"` が右側 `"R"` に上書きされることを確認した。
- [ ] `sort_merge_join` で `2 x 2 = 4` 件の組み合わせがソート順に出力された。
- [ ] `wal_recover` が `{'x': 10}` に正しく復旧することを確認した。
- [ ] 壊して観察する実験で、逆順Undoと `None` 削除が必要な理由を体感した。
