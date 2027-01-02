# Reliable Transport Lab: Internet Checksums and TCP Stream Reassembly

Modern networks are built on top of an unreliable, best-effort packet layer (IP). Packets can suffer bit flips, arrive out of order, duplicate, or disappear altogether. In Stanford CS144, you turn that messy reality into a **reliable byte stream** by layering three clean mechanisms:

1. **RFC 1071 Internet Checksum** — detect corrupted bits.
2. **Stream Reassembler** — turn out-of-order, overlapping segments into a contiguous byte stream within a fixed capacity.
3. **Go-Back-N ARQ** — retransmit packets lost in flight using cumulative ACKs.

## 1. The RFC 1071 16-bit One's Complement Checksum

IPv4, UDP, and TCP all rely on the **Internet checksum** because it is fast to compute in software and hardware and independent of byte endianness once carries are folded.

```text
Input bytes:  [0x01, 0x02, 0x03]  (odd length -> pad with 0x00)
Padded bytes: [0x01, 0x02, 0x03, 0x00]

16-bit big-endian words:
    0x0102
  + 0x0300
  --------
    0x0402   (no carry beyond 16 bits here)

One's complement (~total & 0xFFFF):
    0xFFFF - 0x0402 = 0xFBFD
```

When a sum *does* overflow 16 bits, **carry folding** adds the upper bits (`total >> 16`) back into the low 16 bits (`total & 0xFFFF`):

```text
  0xFFFF + 0x0002 = 0x10001
  fold carry:       0x0001 + 0x0001 = 0x0002
  invert:          ~0x0002 & 0xFFFF = 0xFFFD
```

Why is one's complement so clever? If the sender appends the 2-byte checksum (`big-endian`) to the payload, the receiver simply computes the checksum over `payload + checksum`. Because `total + (~total)` equals `0xFFFF` (all ones), inverting it produces **`0x0000`** whenever no bits were flipped!

> Edge case: empty input `b""` produces sum `0x0000`, so its checksum is `0xFFFF`.

## 2. TCP Stream Reassembly Within a Bounded Window

Even when every checksum passes, packets traveling across different routers arrive in arbitrary order. The receiver allocates a fixed **capacity window** `[0, capacity)` and feeds arriving segments `(index, text)` into its reassembler:

```text
capacity = 8  (valid indices: 0, 1, 2, 3, 4, 5, 6, 7)

  index:   0   1   2   3   4   5   6   7   | 8   9 (clamped!)
         +---+---+---+---+---+---+---+---+
  seg 1  |   |   | c | d | e |   |   |   |   (2, "cde") -> unassembled=3
  seg 2  |   |   |   |   |   |   | g | h | i (6, "ghi") -> 'i' clamped!
  seg 3  | a | b | c |   |   |   |   |   |   (0, "abc") -> overlap at 2!
         +---+---+---+---+---+---+---+---+
  result: contiguous = "abcde" (0..4), gap at 5, unassembled = 2 (indices 6,7)
```

Notice the exact boundary rules:
- Clamp `start = max(0, index)` and `end = min(capacity, index + len(text))`.
- If `start >= end`, the segment lies entirely outside the window and contributes nothing.
- For overlapping offsets, write the slice into a dict keyed by offset (if content differs, the later segment wins).
- Walk `i = 0, 1, ...` while `i < capacity` and `i in buf` to produce `contiguous_text`.
- `unassembled_bytes` counts stored offsets `pos >= len(contiguous_text)` inside `[0, capacity)`.

Real TCP receivers use this exact buffer accounting to compute the advertised `rwnd` (receive window) you learned about in `s4.m05.u08`.

## 3. Go-Back-N ARQ and Cumulative ACKs

When a packet vanishes silently, the receiver never sees it and cannot advance its **cumulative ACK**. In **Go-Back-N**, the sender transmits an entire window `[base, min(base + window_size, total_packets))` each round:

```text
total_packets = 5, window_size = 3, drop_once = {1}

Round 1: send [0, 1, 2]  -- pkt 1 LOST!  --> ACK 0, next base = 1  (tx = 3)
Round 2: send [1, 2, 3]  -- all arrive!  --> ACK 3, next base = 4  (tx = 6)
Round 3: send [4]        -- all arrive!  --> ACK 4, next base = 5  (tx = 7)
```

Notice the tradeoff: Go-Back-N is super simple because the sender only tracks one `base` pointer, but losing packet `1` forces it to retransmit packet `2` even though `2` originally arrived intact. When packet loss rates rise or windows grow huge (high bandwidth-delay product), modern TCP adds **SACK** (Selective ACK) to retransmit only the truly missing ranges.

## Common Implementation Traps

1. **Dropping carries instead of folding**: Writing `total &= 0xFFFF` discards overflow bits and breaks RFC 1071 verification on nearly all real packets.
2. **Forgetting the odd-length pad**: Ignoring the last byte (or shifting it into the low byte instead of the high byte) corrupts checksums on odd-length messages.
3. **Counting out-of-window bytes as unassembled**: Failing to clamp `end = min(capacity, index + len(text))` lets bytes at index `>= capacity` sneak into the buffer.
4. **Clearing multiple drops in one Go-Back-N round**: Because the first dropped packet stops the cumulative ACK immediately, only the *first* lost packet in the window is removed from `remaining_drops` per round (`break` right after finding it).

## ポイント要約（日本語）

- **インターネットチェックサム（RFC 1071）**：奇数長なら末尾に `0x00` を補い、ビッグエンディアン16ビット語を足し合わせ、16ビットを超えた桁上がり（**キャリー折り返し**）を戻してから全ビット反転（**1の補数**）する。受信側でペイロード＋チェックサムを再計算すると、破損なしなら **`0x0000`** になる。
- **ストリーム再構成（Stream Reassembly）**：IP層は順不同・重複・重なりを許すため、受信側は `[0, capacity)` にクランプしながらオフセット付きバッファへ格納し、先頭 `0` から連続した部分だけをアプリへ渡す。ギャップより後ろで待機しているバイト数が **unassembled_bytes**。
- **Go-Back-N ARQ**：ウィンドウ内の先頭パケット `k` が欠損すると、累積ACKが `k` で止まるため、次ラウンドは `k` からウィンドウ全体を再送する。制御が単純な反面、大きなウィンドウで欠損が起きると再送の無駄が増える。
- **よくある実装ミス**：キャリー折り返し忘れ（`& 0xFFFF` で切り捨て）、奇数長パディング忘れ、`capacity` 以上のオフセットをバッファに残すこと、1ラウンドで複数の欠損フラグを消してしまうこと。
