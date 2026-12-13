import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RecommendAdaptation(unittest.TestCase):
    def test_selects_expected_strategy(self):
        self.assertEqual(practice.recommend_adaptation(True, False, 0, False), "rag")
        self.assertEqual(practice.recommend_adaptation(False, False, 500, True), "rag")
        self.assertEqual(practice.recommend_adaptation(False, True, 200, False), "lora")
        self.assertEqual(practice.recommend_adaptation(True, True, 400, True), "hybrid")
        self.assertEqual(practice.recommend_adaptation(False, True, 50, False), "prompting")
        self.assertEqual(practice.recommend_adaptation(False, False, 0, False), "prompting")

    def test_rejects_negative_examples(self):
        with self.assertRaisesRegex(ValueError, "^invalid labeled_examples$"):
            practice.recommend_adaptation(False, True, -1, False)


class EstimateLoraFootprint(unittest.TestCase):
    def test_computes_parameter_counts_and_mb(self):
        stats = practice.estimate_lora_footprint(
            hidden_dim=4096, num_layers=32, rank=8, matrices_per_layer=4, bytes_per_param=2
        )
        self.assertEqual(stats["full_matrix_params"], 2_147_483_648)
        self.assertEqual(stats["adapter_params"], 8_388_608)
        self.assertAlmostEqual(stats["reduction_ratio"], 8_388_608 / 2_147_483_648, places=9)
        self.assertAlmostEqual(stats["adapter_mb"], 16.777216, places=6)

    def test_rejects_invalid_lora_dimensions(self):
        for bad in ((0, 32, 8), (4096, 0, 8), (4096, 32, 0), (64, 4, 65)):
            with self.assertRaisesRegex(ValueError, "^invalid lora configuration$"):
                practice.estimate_lora_footprint(*bad)


class EstimateTrainingVramGb(unittest.TestCase):
    def test_computes_qlora_and_fp16_vram_breakdown(self):
        qlora = practice.estimate_training_vram_gb(
            base_params_b=7.0,
            adapter_params_m=10.0,
            base_bits=4,
            optimizer_bytes_per_trainable=8,
            activation_gb=2.0,
        )
        self.assertAlmostEqual(qlora["weights_gb"], 3.5, places=6)
        self.assertAlmostEqual(qlora["adapter_gb"], 0.02, places=6)
        self.assertAlmostEqual(qlora["optimizer_gb"], 0.08, places=6)
        self.assertAlmostEqual(qlora["total_gb"], 5.6, places=6)

        fp16 = practice.estimate_training_vram_gb(7.0, 10.0, base_bits=16, activation_gb=3.0)
        self.assertAlmostEqual(fp16["weights_gb"], 14.0, places=6)
        self.assertAlmostEqual(fp16["total_gb"], 17.1, places=6)

    def test_rejects_invalid_vram_inputs(self):
        with self.assertRaisesRegex(ValueError, "^invalid vram parameters$"):
            practice.estimate_training_vram_gb(0.0, 10.0)
        with self.assertRaisesRegex(ValueError, "^invalid vram parameters$"):
            practice.estimate_training_vram_gb(7.0, 10.0, base_bits=3)
        with self.assertRaisesRegex(ValueError, "^invalid vram parameters$"):
            practice.estimate_training_vram_gb(7.0, -1.0)
