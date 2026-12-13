# Hands-on · simulate ABR rendition switching

This is optional. Run Python 3 in your terminal to trace how an ABR player adapts as network bandwidth fluctuates.

```sh
python3 -c '
renditions = [("360p", 800), ("720p", 2500), ("1080p", 5000)]
for bw in [7000, 3500, 1500, 600, 6500]:
    budget = bw * 0.8
    fit = [r for r in renditions if r[1] <= budget]
    chosen = max(fit, key=lambda r: r[1]) if fit else min(renditions, key=lambda r: r[1])
    print(f"bw={bw}kbps budget={budget:.0f}kbps -> {chosen[0]}")
'
```

Expect `1080p`, `720p`, `360p`, `360p`, `1080p`.

- [ ] Run the snippet and verify the rendition switches.
- [ ] Add `("4K", 15000)` and test `bw=20000`.
