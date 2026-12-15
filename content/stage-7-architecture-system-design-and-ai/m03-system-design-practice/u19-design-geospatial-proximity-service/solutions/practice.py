def encode_geohash(lat, lon, precision=6):
    if (
        isinstance(lat, bool)
        or not isinstance(lat, (int, float))
        or isinstance(lon, bool)
        or not isinstance(lon, (int, float))
        or not (-90.0 <= lat <= 90.0)
        or not (-180.0 <= lon <= 180.0)
        or type(precision) is not int
        or not (1 <= precision <= 12)
    ):
        raise ValueError("Invalid coordinate or precision")
    base32 = "0123456789bcdefghjkmnpqrstuvwxyz"
    lat_range = [-90.0, 90.0]
    lon_range = [-180.0, 180.0]
    even_bit = True
    ch = 0
    bits = 0
    out = []
    while len(out) < precision:
        if even_bit:
            mid = (lon_range[0] + lon_range[1]) / 2.0
            if lon >= mid:
                ch = (ch << 1) | 1
                lon_range[0] = mid
            else:
                ch = ch << 1
                lon_range[1] = mid
        else:
            mid = (lat_range[0] + lat_range[1]) / 2.0
            if lat >= mid:
                ch = (ch << 1) | 1
                lat_range[0] = mid
            else:
                ch = ch << 1
                lat_range[1] = mid
        even_bit = not even_bit
        bits += 1
        if bits == 5:
            out.append(base32[ch])
            ch = 0
            bits = 0
    return "".join(out)


def haversine_km(lat1, lon1, lat2, lon2):
    import math

    for lat, lon in ((lat1, lon1), (lat2, lon2)):
        if (
            isinstance(lat, bool)
            or not isinstance(lat, (int, float))
            or isinstance(lon, bool)
            or not isinstance(lon, (int, float))
            or not (-90.0 <= lat <= 90.0)
            or not (-180.0 <= lon <= 180.0)
        ):
            raise ValueError("Invalid latitude or longitude")
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2.0) ** 2
    )
    return 2.0 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))


def find_nearby_places(places, center_lat, center_lon, radius_km, allowed_prefixes):
    import math

    def valid_coord(lat, lon):
        return (
            not isinstance(lat, bool)
            and isinstance(lat, (int, float))
            and not isinstance(lon, bool)
            and isinstance(lon, (int, float))
            and -90.0 <= lat <= 90.0
            and -180.0 <= lon <= 180.0
        )

    def encode(lat, lon, precision):
        base32 = "0123456789bcdefghjkmnpqrstuvwxyz"
        lat_r, lon_r = [-90.0, 90.0], [-180.0, 180.0]
        even, ch, bits, out = True, 0, 0, []
        while len(out) < precision:
            if even:
                mid = (lon_r[0] + lon_r[1]) / 2.0
                if lon >= mid:
                    ch = (ch << 1) | 1
                    lon_r[0] = mid
                else:
                    ch = ch << 1
                    lon_r[1] = mid
            else:
                mid = (lat_r[0] + lat_r[1]) / 2.0
                if lat >= mid:
                    ch = (ch << 1) | 1
                    lat_r[0] = mid
                else:
                    ch = ch << 1
                    lat_r[1] = mid
            even = not even
            bits += 1
            if bits == 5:
                out.append(base32[ch])
                ch, bits = 0, 0
        return "".join(out)

    if not valid_coord(center_lat, center_lon):
        raise ValueError("Invalid center coordinate")
    if isinstance(radius_km, bool) or not isinstance(radius_km, (int, float)) or radius_km <= 0:
        raise ValueError("radius_km must be positive")
    prefixes = tuple(allowed_prefixes)
    if not prefixes:
        return []
    for prefix in prefixes:
        if not isinstance(prefix, str) or not prefix:
            raise ValueError("Each prefix must be a non-empty string")
    gh_len = min(12, max(6, max(len(p) for p in prefixes)))
    matches = []
    for place in places:
        plat, plon = place["lat"], place["lon"]
        if not valid_coord(plat, plon):
            raise ValueError("Invalid place coordinate")
        gh = encode(plat, plon, gh_len)
        if not any(gh.startswith(prefix) for prefix in prefixes):
            continue
        dlat = math.radians(plat - center_lat)
        dlon = math.radians(plon - center_lon)
        a = (
            math.sin(dlat / 2.0) ** 2
            + math.cos(math.radians(center_lat))
            * math.cos(math.radians(plat))
            * math.sin(dlon / 2.0) ** 2
        )
        dist = 2.0 * 6371.0 * math.asin(min(1.0, math.sqrt(a)))
        if dist <= radius_km:
            matches.append({
                "id": place["id"],
                "geohash": gh,
                "distance_km": round(dist, 3),
            })
    matches.sort(key=lambda item: (item["distance_km"], item["id"]))
    return matches
