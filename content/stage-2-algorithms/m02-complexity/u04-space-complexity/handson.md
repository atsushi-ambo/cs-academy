# Hands-on: Measuring peak space, live slices, and in-place loops

Work in a scratch folder outside the course repository using Python 3.10+.

## 1. Peak live slots: slice recursion (`O(n²)`) vs. index recursion (`O(n)`)

Save this script as `space_lab.py` and run `python3 space_lab.py`:

```python
def measure_slice_peak(n):
    live, peak = 0, 0
    def held(xs):
        nonlocal live, peak
        live += len(xs)
        peak = max(peak, live)
        if xs:
            held(xs[1:])
        live -= len(xs)
    held(list(range(n)))
    return peak

def measure_index_frames(n):
    live, peak = 0, 0
    def visit(xs, i):
        nonlocal live, peak
        live += 1
        peak = max(peak, live)
        if i < len(xs):
            visit(xs, i + 1)
        live -= 1
    visit(list(range(n)), 0)
    return peak

for n in (0, 1, 4, 8, 16):
    print(f"n={n:<2} slice_peak_slots={measure_slice_peak(n):<3} index_peak_frames={measure_index_frames(n)}")
```

Expected output:

```text
n=0  slice_peak_slots=0   index_peak_frames=1
n=1  slice_peak_slots=1   index_peak_frames=2
n=4  slice_peak_slots=10  index_peak_frames=5
n=8  slice_peak_slots=36  index_peak_frames=9
n=16 slice_peak_slots=136 index_peak_frames=17
```

Look at `n = 16`: slicing keeps `16 + 15 + ... + 1 = 136` list slots alive simultaneously (`O(n²)`), whereas index recursion holds only `17` frames (`O(n)`) pointing to the same list.

## 2. Extra space `O(n)` copy vs. `O(1)` in-place update

Run this CLI check to compare a copy-returning function against an in-place loop (and watch the original list):

```bash
python3 -c '
def clear_neg_copy(values):
    return [0 if v < 0 else v for v in values]   # O(n) extra space

def clear_neg_inplace(values):
    for i in range(len(values)):                 # O(1) extra space
        if values[i] < 0:
            values[i] = 0

orig = [3, -2, 0, -5]
copied = clear_neg_copy(orig)
print("after copy: orig=", orig, "copied=", copied)
clear_neg_inplace(orig)
print("after inplace: orig=", orig)
print("empty:", clear_neg_copy([]))
'
```

Expected output:

```text
after copy: orig= [3, -2, 0, -5] copied= [3, 0, 0, 0]
after inplace: orig= [3, 0, 0, 0]
empty: []
```

## セルフチェック（日本語）

- [ ] `xs[1:]` を渡す再帰では、全フレームのスライスが同時に生存し `n(n+1)/2` スロット（`O(n²)`）消費することを確認した。
- [ ] 同じリストを添字 `i` で渡す再帰は、スタック深さ分のフレーム（`O(n)`）に抑えられることを確かめた。
- [ ] インプレース更新（`O(1)` 補助空間）は元のリストを書き換えるトレードオフがあることを確認した。
