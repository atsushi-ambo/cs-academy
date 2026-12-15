def select_abr_rendition(bandwidth_kbps, renditions, safety_factor=0.8):
    if not renditions or bandwidth_kbps < 0 or not (0 < safety_factor <= 1):
        raise ValueError("Invalid ABR parameters")
    budget = bandwidth_kbps * safety_factor
    eligible = [r for r in renditions if r["bitrate_kbps"] <= budget]
    if eligible:
        return max(eligible, key=lambda r: r["bitrate_kbps"])["name"]
    return min(renditions, key=lambda r: r["bitrate_kbps"])["name"]


def build_hls_playlist(segment_durations, base_url):
    import math

    if (
        not segment_durations
        or any(d <= 0 for d in segment_durations)
        or not isinstance(base_url, str)
        or not base_url
    ):
        raise ValueError("Invalid HLS playlist parameters")
    clean_base = base_url.rstrip("/")
    target = math.ceil(max(segment_durations))
    lines = [
        "#EXTM3U",
        "#EXT-X-VERSION:3",
        f"#EXT-X-TARGETDURATION:{target}",
    ]
    for i, dur in enumerate(segment_durations):
        lines.append(f"#EXTINF:{dur:.3f},")
        lines.append(f"{clean_base}/seg_{i:03d}.ts")
    lines.append("#EXT-X-ENDLIST")
    return "\n".join(lines)


def estimate_cdn_egress_gb(views, duration_sec, bitrate_kbps):
    if views < 0 or duration_sec < 0 or bitrate_kbps < 0:
        raise ValueError("Invalid egress parameters")
    total_kb = views * duration_sec * (bitrate_kbps / 8)
    return round(total_kb / 1_000_000, 2)
