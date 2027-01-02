import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MapThreadToPixel(unittest.TestCase):
    def test_in_bounds_origin_and_offset(self):
        self.assertEqual(practice.map_thread_to_pixel((0, 0), (8, 8), (0, 0), 16, 16), (0, 0))
        self.assertEqual(practice.map_thread_to_pixel((1, 2), (8, 4), (3, 1), 16, 16), (11, 9))

    def test_out_of_bounds_padding_thread_returns_none(self):
        self.assertIsNone(practice.map_thread_to_pixel((1, 0), (8, 8), (2, 0), 10, 10))
        self.assertIsNone(practice.map_thread_to_pixel((0, 1), (8, 8), (0, 2), 10, 10))
        self.assertIsNone(practice.map_thread_to_pixel((0, 0), (8, 8), (7, 7), 7, 7))

    def test_negative_mapped_coord_returns_none(self):
        self.assertIsNone(practice.map_thread_to_pixel((0, 0), (4, 4), (-1, 0), 8, 8))

    def test_invalid_dimensions_raise(self):
        with self.assertRaises(ValueError):
            practice.map_thread_to_pixel((0, 0), (0, 8), (0, 0), 16, 16)
        with self.assertRaises(ValueError):
            practice.map_thread_to_pixel((0, 0), (8, -1), (0, 0), 16, 16)
        with self.assertRaises(ValueError):
            practice.map_thread_to_pixel((0, 0), (8, 8), (0, 0), 0, 16)
        with self.assertRaises(ValueError):
            practice.map_thread_to_pixel((0, 0), (8, 8), (0, 0), 16, -4)


class EstimateTiledBlurLoads(unittest.TestCase):
    def test_even_tiling_radius_one(self):
        result = practice.estimate_tiled_blur_loads(16, 16, 8, 8, 1)
        self.assertEqual(
            result,
            {"naive_reads": 2304, "tiled_reads": 324, "reduction_factor": 7.11},
        )

    def test_clamped_partial_edge_tiles(self):
        result = practice.estimate_tiled_blur_loads(10, 10, 4, 4, 1)
        self.assertEqual(
            result,
            {"naive_reads": 900, "tiled_reads": 196, "reduction_factor": 4.59},
        )

    def test_radius_zero_no_reduction(self):
        result = practice.estimate_tiled_blur_loads(12, 8, 4, 4, 0)
        self.assertEqual(
            result,
            {"naive_reads": 96, "tiled_reads": 96, "reduction_factor": 1.0},
        )

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.estimate_tiled_blur_loads(0, 10, 4, 4, 1)
        with self.assertRaises(ValueError):
            practice.estimate_tiled_blur_loads(10, 10, 0, 4, 1)
        with self.assertRaises(ValueError):
            practice.estimate_tiled_blur_loads(10, 10, 4, 4, -1)


class SimulatePrefillAndDecode(unittest.TestCase):
    def test_typical_prompt_and_generation(self):
        result = practice.simulate_prefill_and_decode(4, 3, 2)
        self.assertEqual(
            result,
            {
                "prefill_waves": 2,
                "decode_steps": 3,
                "total_kv_reads": 15,
                "serial_token_steps": 4,
            },
        )

    def test_zero_output_tokens(self):
        result = practice.simulate_prefill_and_decode(10, 0, 4)
        self.assertEqual(
            result,
            {
                "prefill_waves": 3,
                "decode_steps": 0,
                "total_kv_reads": 0,
                "serial_token_steps": 1,
            },
        )

    def test_single_wave_prefill(self):
        result = practice.simulate_prefill_and_decode(128, 4, 256)
        self.assertEqual(
            result,
            {
                "prefill_waves": 1,
                "decode_steps": 4,
                "total_kv_reads": 128 + 129 + 130 + 131,
                "serial_token_steps": 5,
            },
        )

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.simulate_prefill_and_decode(0, 3, 4)
        with self.assertRaises(ValueError):
            practice.simulate_prefill_and_decode(4, -1, 4)
        with self.assertRaises(ValueError):
            practice.simulate_prefill_and_decode(4, 3, 0)


if __name__ == "__main__":
    unittest.main()
