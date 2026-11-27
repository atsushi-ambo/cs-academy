import ast
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def calls_in(function):
    for node in ast.walk(ast.parse(inspect.getsource(function))):
        if isinstance(node, ast.Call):
            yield node


def called_names(function):
    names = set()
    for node in calls_in(function):
        if isinstance(node.func, ast.Name):
            names.add(node.func.id)
        elif isinstance(node.func, ast.Attribute):
            names.add(node.func.attr)
    return names


def has_format_spec(function):
    return any(isinstance(node, ast.FormattedValue) and node.format_spec is not None
               for node in ast.walk(ast.parse(inspect.getsource(function))))


def has_int_with_base(function):
    return any(isinstance(node.func, ast.Name) and node.func.id == "int"
               and len(node.args) + len(node.keywords) > 1 for node in calls_in(function))


class ToBinary(unittest.TestCase):
    def test_values(self):
        for n in (0, 1, 2, 3, 5, 8, 13, 255, 256, 1000, 999_999, 1_000_000):
            result = practice.to_binary(n)
            self.assertIsInstance(result, str)
            self.assertEqual(result, bin(n)[2:], n)

    def test_zero_and_one(self):
        self.assertEqual(practice.to_binary(0), "0")
        self.assertEqual(practice.to_binary(1), "1")

    def test_no_leading_zero(self):
        for n in range(1, 70):
            self.assertFalse(practice.to_binary(n).startswith("0"), n)

    def test_own_conversion(self):
        banned = {"bin", "format", "hex", "oct"}
        self.assertFalse(called_names(practice.to_binary) & banned, "Build the digits yourself.")
        self.assertFalse(has_format_spec(practice.to_binary), "Do not use a format code.")
        self.assertFalse(has_int_with_base(practice.to_binary))


class FromBinary(unittest.TestCase):
    def test_values(self):
        for text, value in (("0", 0), ("1", 1), ("10", 2), ("1011", 11), ("11111111", 255),
                            ("100000", 32), ("00101", 5), ("0000", 0),
                            ("11111111111111111111", 1048575)):
            result = practice.from_binary(text)
            self.assertEqual(result, value, text)
            self.assertIs(type(result), int)

    def test_round_trip(self):
        for n in (0, 1, 7, 64, 1000, 65535):
            self.assertEqual(practice.from_binary(bin(n)[2:]), n)

    def test_own_conversion(self):
        self.assertFalse(has_int_with_base(practice.from_binary), "Do not give int() a base.")
        self.assertFalse(called_names(practice.from_binary) & {"eval", "bin"})


class BitsNeeded(unittest.TestCase):
    def test_values(self):
        for n, bits in ((0, 1), (1, 1), (2, 2), (3, 2), (4, 3), (7, 3), (8, 4), (255, 8),
                        (256, 9), (1000, 10), (1023, 10), (1024, 11), (10 ** 9, 30)):
            self.assertEqual(practice.bits_needed(n), bits, n)

    def test_matches_python(self):
        for n in range(1, 300):
            self.assertEqual(practice.bits_needed(n), len(bin(n)) - 2, n)

    def test_own_counting(self):
        banned = {"bin", "format", "bit_length", "log", "log2", "log10", "len", "hex", "oct"}
        self.assertFalse(called_names(practice.bits_needed) & banned, "Count the halvings yourself.")
