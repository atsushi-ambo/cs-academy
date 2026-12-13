import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EncodeGeohash(unittest.TestCase):
    def test_known_coordinates(self):
        self.assertEqual(practice.encode_geohash(57.64911, 10.40744, 11), "u4pruydqqvj")
        self.assertEqual(practice.encode_geohash(35.6812, 139.7671, 6), "xn76ur")
        self.assertEqual(practice.encode_geohash(37.7749, -122.4194, 5), "9q8yy")

    def test_invalid_inputs(self):
        for args in ((91.0, 0.0, 6), (0.0, -181.0, 6), (0.0, 0.0, 0), (0.0, 0.0, 13), (True, 0.0, 6)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.encode_geohash(*args)


class HaversineKm(unittest.TestCase):
    def test_zero_and_tokyo_shibuya(self):
        self.assertAlmostEqual(practice.haversine_km(35.6812, 139.7671, 35.6812, 139.7671), 0.0, places=6)
        dist = practice.haversine_km(35.6812, 139.7671, 35.6580, 139.7016)
        self.assertAlmostEqual(dist, 6.46, delta=0.1)

    def test_invalid_coords(self):
        with self.assertRaises(ValueError):
            practice.haversine_km(95.0, 0.0, 0.0, 0.0)


class FindNearbyPlaces(unittest.TestCase):
    def test_prefix_filter_radius_and_sort(self):
        places = [
            {"id": "tokyo_cafe", "lat": 35.6820, "lon": 139.7680},
            {"id": "ginza_cafe", "lat": 35.6719, "lon": 139.7650},
            {"id": "shibuya_cafe", "lat": 35.6580, "lon": 139.7016},
            {"id": "osaka_cafe", "lat": 34.6937, "lon": 135.5023},
        ]
        # Tokyo Station center (35.6812, 139.7671), radius 2.0 km, prefixes covering central Tokyo
        results = practice.find_nearby_places(places, 35.6812, 139.7671, 2.0, ["xn76u", "xn76g"])
        self.assertEqual([r["id"] for r in results], ["tokyo_cafe", "ginza_cafe"])
        self.assertLess(results[0]["distance_km"], results[1]["distance_km"])
        # Empty prefixes yields no candidates
        self.assertEqual(practice.find_nearby_places(places, 35.6812, 139.7671, 5.0, []), [])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            practice.find_nearby_places([], 35.0, 139.0, 0, ["xn76u"])
        with self.assertRaises(ValueError):
            practice.find_nearby_places([], 35.0, 139.0, 2.0, [""])
