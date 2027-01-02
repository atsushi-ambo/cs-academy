# Terminal Lab: Slotted Pages, CLOCK, and LRU-K

このラボでは `python3` を使って、固定長ページへの可変長レコードのパッキング、CLOCK置換、そしてLRU-Kが全件スキャンに強いことを手元で確認します。

## Step 1: Slotted page のパッキングを確認する

```sh
python3 - <<'EOF'
def pack_slotted_page(page_size, records, header_size=8, slot_size=4):
    if not records:
        return []
    usable = page_size - header_size
    pages = []
    count = 0
    free_bytes = usable
    for length in records:
        cost = slot_size + length
        if cost > usable:
            raise ValueError(f"Record length {length} exceeds usable space {usable - slot_size}")
        if cost > free_bytes:
            pages.append({"count": count, "free_bytes": free_bytes})
            count = 0
            free_bytes = usable
        count += 1
        free_bytes -= cost
    pages.append({"count": count, "free_bytes": free_bytes})
    return pages

print("Pack [10, 8, 12]:", pack_slotted_page(40, [10, 8, 12]))
print("Pack [28]:", pack_slotted_page(40, [28]))
EOF
```

期待される出力：

```text
Pack [10, 8, 12]: [{'count': 2, 'free_bytes': 6}, {'count': 1, 'free_bytes': 16}]
Pack [28]: [{'count': 1, 'free_bytes': 0}]
```

## Step 2: CLOCK と LRU-2 vs LRU-1 の比較を実行する

```sh
python3 - <<'EOF'
def simulate_clock_replacer(capacity, accesses):
    if capacity <= 0:
        return []
    frames = [None] * capacity
    hand = 0
    evicted = []
    for page in accesses:
        hit = False
        for i, slot in enumerate(frames):
            if slot is not None and slot[0] == page:
                frames[i] = (page, 1)
                hit = True
                break
        if hit:
            continue
        empty_idx = next((i for i, s in enumerate(frames) if s is None), None)
        if empty_idx is not None:
            frames[empty_idx] = (page, 1)
            continue
        while True:
            cur_page, ref = frames[hand]
            if ref == 1:
                frames[hand] = (cur_page, 0)
                hand = (hand + 1) % capacity
            else:
                evicted.append(cur_page)
                frames[hand] = (page, 1)
                hand = (hand + 1) % capacity
                break
    return evicted

def lru_k_evict(access_log, capacity, k):
    if capacity <= 0:
        return []
    if k <= 0:
        raise ValueError("k must be positive")
    frames = []
    history = {}
    evicted = []
    for page, ts in access_log:
        if page not in frames and len(frames) == capacity:
            victim = min(
                frames,
                key=lambda p: (0, history[p][0]) if len(history[p]) < k else (1, history[p][-k]),
            )
            frames.remove(victim)
            evicted.append(victim)
        if page not in frames:
            frames.append(page)
        history.setdefault(page, []).append(ts)
    return evicted

print("CLOCK:", simulate_clock_replacer(3, [1, 2, 3, 4, 2, 5]))
log = [("IDX", 1), ("IDX", 2), ("HOT", 3), ("HOT", 4), ("S1", 5), ("S2", 6), ("S3", 7)]
print("LRU-1 evicted:", lru_k_evict(log, 3, 1))
print("LRU-2 evicted:", lru_k_evict(log, 3, 2))
EOF
```

`LRU-1` が `IDX` を追い出してしまうのに対し、`LRU-2` はスキャンページ `S1`, `S2` を先に追い出して `IDX` と `HOT` を守り切ることを確認してください。

## Step 3: 壊して観察する

1. Step 1 の `cost = slot_size + length` を `cost = length` に書き換え、`pack_slotted_page(40, [28])` や `pack_slotted_page(40, [30])` が誤って通ったり `free_bytes` が負になることを観察する。
2. Step 2 の `history[p][-k]` を `history[p][-1]` に変えて、`LRU-2 evicted:` が `LRU-1 evicted:` と同じ結果（`IDX` が追い出される）に退化することを観察する。

## チェックリスト

- [ ] `pack_slotted_page(40, [10, 8, 12])` の2ページ分の出力を確認した。
- [ ] CLOCK で `2` がセカンドチャンスにより生き残ることを確認した。
- [ ] `LRU-2` がシーケンシャルスキャンから `IDX` を守ることを確認した。
- [ ] 壊して観察する2つの実験で、バグの症状を自分の目で確かめた。
