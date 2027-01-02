# Linux Network & Performance Diagnostics: Sockets, ethtool Drops, and Profiling

When a Linux service slows down or drops requests, guessing wastes precious incident minutes. Experienced operators work from the wire up into user space using three crisp evidence sources: **NIC counter deltas** (`ethtool -S`), **socket queue states** (`ss`), and **folded CPU stack profiles** (flame graphs). This unit turns each signal into a small, testable diagnostic model.

## Diagnostic Pipeline: Wire to CPU

Think of every incoming request as traveling through three checkpoints before finishing:

```text
[ NIC & Ring Buffer ] ---> [ Kernel Socket Queues ] ---> [ User-Space CPU ]
  ethtool -S deltas          ss -tinp (Recv-Q/Send-Q)      folded stacks / leaf frame
  rx_missed_errors           ESTAB / CLOSE-WAIT            on-CPU hotspot (%)
  rx_dropped / tx_dropped    TIME-WAIT backlogs            caller -> callee path
```

- Loss at checkpoint 1 (`rx_missed_errors`, `rx_dropped`, `rx_crc_errors`) means packets never even reached the socket layer.
- Congestion at checkpoint 2 (`Recv-Q > 0`, `Send-Q > 0`, growing `CLOSE-WAIT`) means the kernel is holding bytes that user space or the peer is failing to drain.
- Saturation at checkpoint 3 (a dominant **leaf frame** in CPU samples) explains *why* user space or kernel **softirq** threads cannot keep pace.

## 1. NIC Counters: Why Deltas Matter

Drivers expose cumulative hardware and kernel counters via `ethtool -S <iface>` or `/sys/class/net/<iface>/statistics/`. Because those numbers count from boot (or last interface reset), a single reading like `rx_dropped: 420` is ambiguous—it could be a historical burst from last month.

Taking two snapshots (`before_stats`, `after_stats`) a few seconds apart turns raw totals into actionable rates:

| Counter suffix / example | Typical meaning when delta > 0 |
| --- | --- |
| `rx_missed_errors` | **Ring buffer** full; kernel could not drain packets fast enough (check **softirq** CPU) |
| `rx_dropped` | Packet discarded in the receive path (memory pressure, buffer limit, policy) |
| `rx_crc_errors` | Corrupted Ethernet frame on the wire (cable, optic, duplex mismatch) |
| `tx_dropped` | Transmit queue full or outbound drop before leaving the NIC |

Notice three subtle rules when writing `detect_nic_drops(before_stats, after_stats)`:
1. **Check the union of keys**: A counter may appear only in `after_stats` (first non-zero drop) or only in `before_stats`; treat missing entries as `0`.
2. **Filter carefully**: Inspect every key ending in `"dropped"` or `"errors"`. Ignore healthy traffic counters like `rx_packets` or `tx_bytes`.
3. **Fail loudly on resets**: If `delta < 0`, the interface counters reset or rolled backward. Raise `ValueError` rather than silently reporting zero drops.

### Worked Trace: `detect_nic_drops`

Given:
- `before_stats = {"rx_packets": 1000, "rx_dropped": 12, "tx_dropped": 0}`
- `after_stats = {"rx_packets": 1500, "rx_dropped": 12, "tx_dropped": 4, "rx_missed_errors": 2}`

| Key | Ends in `dropped`/`errors`? | `after - before` | Included in `deltas`? |
| --- | --- | ---: | --- |
| `rx_packets` | No | +500 | No |
| `rx_dropped` | Yes | 0 | No (flat) |
| `rx_missed_errors` | Yes | +2 | Yes |
| `tx_dropped` | Yes | +4 | Yes |

Result: `{"has_drops": True, "deltas": {"rx_missed_errors": 2, "tx_dropped": 4}}` (sorted by key).

## 2. Socket States and Queue Depths (`ss`)

The `ss` utility inspects live sockets directly from the Linux kernel. Common flags include `ss -tan` (TCP, all, numeric) and `ss -tinp` (TCP info, numeric, owning process). Each socket reports a **socket state** plus two queue depths:

- **`Recv-Q`**: For `ESTAB` sockets, unread bytes sitting in the kernel buffer waiting for the app's `recv()` call. For `LISTEN` sockets, queued connections awaiting `accept()`.
- **`Send-Q`**: Bytes queued in the send buffer awaiting transmission or peer ACK.

| State | Meaning | Operational hint |
| --- | --- | --- |
| `LISTEN` | Accepting new connections | High `Recv-Q` = accept backlog saturated |
| `ESTAB` | Active bidirectional connection | High `Recv-Q` = slow app; high `Send-Q` = slow peer/link |
| `CLOSE-WAIT` | Peer closed; waiting for local `close()` | Rising count almost always indicates a **socket leak** in app code |
| `TIME-WAIT` | Waiting out delayed packets after closing | High count during short-lived HTTP bursts; normal up to a point |

In our diagnostic helper `summarize_socket_states(sockets)`, a socket is marked **congested** whenever `recv_q > 0 or send_q > 0`. Using `or` (not `and`) is essential because receive stalls and send stalls usually happen independently.

## 3. Folded CPU Stack Profiling and Flame Graphs

Sampling profilers (`perf`, eBPF stack profilers, Python sampling profilers) interrupt execution on a timer and record the call stack. Converting those samples into **folded stack** lines produces plain text where frames are separated by semicolons from root caller to active callee:

```text
main;handle_http;render_json;encode_utf8
main;handle_http;render_json;encode_utf8
main;handle_http;compress_gzip
main;healthcheck
```

The rightmost non-empty token is the **leaf frame**—the function literally executing on-CPU when the sample fired. Counting leaf frames across all non-empty samples gives each function's self-CPU share:

| Leaf frame | Count | Share (`round(100.0 * count / total, 1)`) |
| --- | ---: | ---: |
| `encode_utf8` | 2 | `50.0` |
| `compress_gzip` | 1 | `25.0` |
| `healthcheck` | 1 | `25.0` |

A **flame graph** stacks those exact same lines visually: box width equals sample percentage, vertical height equals call depth, and the top plateau of wide towers immediately highlights hot leaf frames.

### Tie-Breaking and Edge Cases in `find_hot_frames`

1. Validate `top_k >= 1`; raise `ValueError` otherwise.
2. Split each sample on `";"` and discard whitespace-only segments so trailing semicolons (`"main;foo;"`) or blank lines (`"   "`) never distort `total` or produce `""` frames.
3. Return `[]` if no non-empty samples remain.
4. Sort by `(-count, frame)` so ties are deterministic (highest count first, then alphabetical frame name).

## Common Mistakes to Watch Out For

1. **Treating raw `ethtool -S` values as current drops**: Always subtract two snapshots (`after - before`).
2. **Ignoring counter rollbacks**: A negative delta is not "zero drops"; it signals a reset and must raise `ValueError`.
3. **Using `and` instead of `or` for congestion**: A slow reader raises `Recv-Q` alone; a slow network raises `Send-Q` alone.
4. **Dividing by `len(stack_samples)` instead of valid sample count**: Blank or whitespace-only samples would understate every hot frame's CPU share.
5. **Picking the root frame `frames[0]` instead of `frames[-1]`**: Almost every sample starts at `main`; the on-CPU hotspot lives at the rightmost **leaf frame**.

## ポイント要約（日本語）

- **NICドロップの観測は差分が必須**：`ethtool -S` の値は起動時からの累積値なので、`before` と `after` の差分（`delta > 0`）で初めて現在の **パケットドロップ** が分かる。`delta < 0` はカウンタリセットを意味するため `ValueError` で明示的に検知する。
- **`ss` によるソケット診断**：`Recv-Q`（未読受信データ）や `Send-Q`（未送信・ACK待ちデータ）のどちらかが `> 0` なら滞留とみなす。`CLOSE-WAIT` の増加はアプリ側の `close()` 漏れを示す典型サイン。
- **folded stack とリーフフレーム**：セミコロン区切りのスタックサンプルの**右端（`frames[-1]`）**がサンプリング時にCPU上で動いていた関数（**leaf frame**）。空サンプルを除いた件数を分母にして割合を算出し、頻度降順・名前昇順で並べると **flame graph** と一致するホットスポットが見える。
- **3層をつないで切り分ける**：NICドロップ → ソケット滞留 → CPUプロファイルの順に追うと、「回線・ドライバ」「アプリ待ち・リーク」「CPU飽和関数」のどこが真因かを短時間で特定できる。
