def select_abr_rendition(bandwidth_kbps, renditions, safety_factor=0.8):
    raise NotImplementedError


def build_hls_playlist(segment_durations, base_url):
    raise NotImplementedError


def estimate_cdn_egress_gb(views, duration_sec, bitrate_kbps):
    raise NotImplementedError
