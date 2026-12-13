import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SelectAbrRendition(unittest.TestCase):
    def test_selects_and_falls_back(self):
        renditions = [
            {"name": "360p", "bitrate_kbps": 800},
            {"name": "720p", "bitrate_kbps": 2500},
            {"name": "1080p", "bitrate_kbps": 5000},
        ]
        self.assertEqual(practice.select_abr_rendition(7000, renditions), "1080p")
        self.assertEqual(practice.select_abr_rendition(3500, renditions), "720p")
        self.assertEqual(practice.select_abr_rendition(500, renditions), "360p")

    def test_invalid_inputs(self):
        r = [{"name": "360p", "bitrate_kbps": 800}]
        for args in ((1000, [], 0.8), (-1, r, 0.8), (1000, r, 0), (1000, r, 1.2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.select_abr_rendition(*args)


class BuildHlsPlaylist(unittest.TestCase):
    def test_valid_playlist(self):
        out = practice.build_hls_playlist([4.0, 5.2], "https://cdn.example/v1/")
        expected = "\n".join([
            "#EXTM3U",
            "#EXT-X-VERSION:3",
            "#EXT-X-TARGETDURATION:6",
            "#EXTINF:4.000,",
            "https://cdn.example/v1/seg_000.ts",
            "#EXTINF:5.200,",
            "https://cdn.example/v1/seg_001.ts",
            "#EXT-X-ENDLIST",
        ])
        self.assertEqual(out, expected)

    def test_invalid_inputs(self):
        for args in (([], "https://cdn.example"), ([4.0, 0], "https://cdn.example"), ([4.0], "")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.build_hls_playlist(*args)


class EstimateCdnEgressGb(unittest.TestCase):
    def test_egress_math(self):
        # 1000 views * 100s * (8000 / 8) KB = 100,000,000 KB = 100.0 GB
        self.assertEqual(practice.estimate_cdn_egress_gb(1000, 100, 8000), 100.0)
        self.assertEqual(practice.estimate_cdn_egress_gb(0, 600, 5000), 0.0)

    def test_invalid_inputs(self):
        for args in ((-1, 10, 1000), (10, -1, 1000), (10, 10, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.estimate_cdn_egress_gb(*args)
