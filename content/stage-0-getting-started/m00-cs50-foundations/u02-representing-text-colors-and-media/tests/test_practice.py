import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DecodeAsciiCodes(unittest.TestCase):
    def test_word(self):
        self.assertEqual(practice.decode_ascii_codes([72, 105]), "Hi")

    def test_empty(self):
        self.assertEqual(practice.decode_ascii_codes([]), "")

    def test_letters_and_symbols(self):
        self.assertEqual(practice.decode_ascii_codes([67, 83, 53, 48, 33]), "CS50!")


class RgbToHex(unittest.TestCase):
    def test_standard_colors(self):
        self.assertEqual(practice.rgb_to_hex(255, 128, 0), "#FF8000")
        self.assertEqual(practice.rgb_to_hex(0, 0, 0), "#000000")
        self.assertEqual(practice.rgb_to_hex(255, 255, 255), "#FFFFFF")

    def test_clamping_and_padding(self):
        self.assertEqual(practice.rgb_to_hex(-5, 300, 15), "#00FF0F")
        self.assertEqual(practice.rgb_to_hex(1, 10, 16), "#010A10")


class Utf8ByteSize(unittest.TestCase):
    def test_ascii(self):
        self.assertEqual(practice.utf8_byte_size(""), 0)
        self.assertEqual(practice.utf8_byte_size("Hi"), 2)

    def test_japanese_and_emoji(self):
        self.assertEqual(practice.utf8_byte_size("あ"), 3)
        self.assertEqual(practice.utf8_byte_size("あいう"), 9)
        self.assertEqual(practice.utf8_byte_size("🚀"), 4)
        self.assertEqual(practice.utf8_byte_size("Aあ🚀"), 8)


if __name__ == "__main__":
    unittest.main()
