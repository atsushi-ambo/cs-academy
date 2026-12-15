# Hands-on · encode a Geohash and measure Haversine distance

This is optional. Run Python 3 in your terminal to encode Tokyo Station (`35.6812, 139.7671`) to Geohash and compute the distance to Shibuya Station (`35.6580, 139.7016`).

```sh
python3 -c '
import math
BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"
def geohash(lat, lon, prec=6):
    lat_r, lon_r = [-90.0, 90.0], [-180.0, 180.0]
    even, ch, bits, out = True, 0, 0, []
    while len(out) < prec:
        if even:
            mid = (lon_r[0] + lon_r[1]) / 2
            if lon >= mid: ch = (ch << 1) | 1; lon_r[0] = mid
            else: ch = ch << 1; lon_r[1] = mid
        else:
            mid = (lat_r[0] + lat_r[1]) / 2
            if lat >= mid: ch = (ch << 1) | 1; lat_r[0] = mid
            else: ch = ch << 1; lat_r[1] = mid
        even = not even
        bits += 1
        if bits == 5:
            out.append(BASE32[ch])
            ch, bits = 0, 0
    return "".join(out)

print("Tokyo:", geohash(35.6812, 139.7671, 6))
print("Shibuya:", geohash(35.6580, 139.7016, 6))
dlat = math.radians(35.6580 - 35.6812)
dlon = math.radians(139.7016 - 139.7671)
a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(35.6812)) * math.cos(math.radians(35.6580)) * math.sin(dlon / 2) ** 2
print("Distance km:", round(2 * 6371.0 * math.asin(math.sqrt(a)), 2))
'
```

Expect `Tokyo: xn76ur`, `Shibuya: xn76f7`, and `Distance km: 6.46`.

- [ ] Run the snippet and notice both stations share the 4-char regional prefix `xn76` while diverging at precision 5.
- [ ] Change `prec=6` to `prec=4` to verify both map to the same coarse cell `xn76`.
