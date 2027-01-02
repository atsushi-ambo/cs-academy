# Terminal Lab: Inspect Bytes, Hex Colors, and Raw Media Sizes

Run these short commands in your macOS or Linux terminal with `python3` to see ASCII, UTF-8 byte counts, RGB hex conversion, and uncompressed media sizes firsthand.

## Step 1: Explore ASCII and UTF-8 bytes

```sh
python3 - <<'EOF'
codes = [72, 105, 33]
print("Decoded:", "".join(chr(c) for c in codes))

for sample in ["Hi", "あいう", "🚀", "Python入門"]:
    raw = sample.encode("utf-8")
    print(f"{sample:<10} chars={len(sample):<2} utf8_bytes={len(raw):<2} hex={raw.hex()}")
EOF
```

Expected output:

```text
Decoded: Hi!
Hi         chars=2  utf8_bytes=2  hex=4869
あいう        chars=3  utf8_bytes=9  hex=e38182e38184e38186
🚀          chars=1  utf8_bytes=4  hex=f09f9a80
Python入門   chars=8  utf8_bytes=12 hex=507974686f6ee585a5e99680
```

## Step 2: Test RGB clamping and raw media size math

```sh
python3 - <<'EOF'
def rgb_to_hex(r, g, b):
    def clamp(v):
        return max(0, min(255, v))
    return f"#{clamp(r):02X}{clamp(g):02X}{clamp(b):02X}"

print("orange:", rgb_to_hex(255, 128, 0))
print("clamped:", rgb_to_hex(-5, 300, 15))

hd_bytes = 1920 * 1080 * 3
audio_1min_bytes = 44100 * 2 * 2 * 60
print(f"1920x1080 raw RGB: {hd_bytes:,} bytes ({hd_bytes / 1_000_000:.2f} MB)")
print(f"1 min raw stereo audio: {audio_1min_bytes:,} bytes ({audio_1min_bytes / 1_000_000:.2f} MB)")
EOF
```

Expected output:

```text
orange: #FF8000
clamped: #00FF0F
1920x1080 raw RGB: 6,220,800 bytes (6.22 MB)
1 min raw stereo audio: 10,584,000 bytes (10.58 MB)
```

## Step 3: Break and observe

1. In Step 2, change `:02X` to `:X` and rerun. Observe what happens to `rgb_to_hex(-5, 300, 15)` (`#0FFF` instead of `#00FF0F`!).
2. In Step 2, remove `clamp(...)` and call `rgb_to_hex(-5, 300, 15)`. Observe how `-5` and `300` break the 6-digit format.

## Checklist

- [ ] You verified `"Hi"` is 2 bytes, `"あいう"` is 9 bytes, and `"🚀"` is 4 bytes in UTF-8.
- [ ] You saw `rgb_to_hex(255, 128, 0)` produce `#FF8000` and `rgb_to_hex(-5, 300, 15)` produce `#00FF0F`.
- [ ] You observed what breaks when `:02X` or clamping is removed.
- [ ] You saw why raw 1080p images (~6.22 MB) and audio (~10.58 MB/min) need compression.
