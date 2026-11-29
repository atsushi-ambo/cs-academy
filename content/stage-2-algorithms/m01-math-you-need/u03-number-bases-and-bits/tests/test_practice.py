import ast
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def tree(function):
    return ast.parse(inspect.getsource(function))


def called_names(function):
    names = set()
    for node in ast.walk(tree(function)):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                names.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                names.add(node.func.attr)
    return names


def int_with_base(function):
    return any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "int"
               and len(node.args) + len(node.keywords) > 1 for node in ast.walk(tree(function)))


def has_format_spec(function):
    return any(isinstance(node, ast.FormattedValue) and node.format_spec is not None
               for node in ast.walk(tree(function)))


def uses_operator(function, kinds):
    return any(isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, kinds)
               for node in ast.walk(tree(function)))


class ToBase(unittest.TestCase):
    def reference(self, n, base):
        digits = "0123456789abcdef"
        text = ""
        while n:
            text = digits[n % base] + text
            n //= base
        return text or "0"

    def test_known_values(self):
        for n, base, text in ((0, 2, "0"), (0, 16, "0"), (255, 16, "ff"), (8, 8, "10"),
                              (13, 2, "1101"), (255, 2, "11111111"), (35, 16, "23"),
                              (4095, 16, "fff"), (10, 10, "10"), (10 ** 9, 16, "3b9aca00")):
            self.assertEqual(practice.to_base(n, base), text, (n, base))

    def test_all_bases(self):
        for base in range(2, 17):
            for n in (0, 1, base - 1, base, base + 1, base * base, 12345, 10 ** 9):
                self.assertEqual(practice.to_base(n, base), self.reference(n, base), (n, base))

    def test_round_trip_with_int(self):
        for base in (2, 8, 16):
            for n in (1, 77, 500, 65535):
                self.assertEqual(int(practice.to_base(n, base), base), n)

    def test_own_conversion(self):
        banned = {"bin", "hex", "oct", "format"}
        self.assertFalse(called_names(practice.to_base) & banned, "Build the digits yourself.")
        self.assertFalse(int_with_base(practice.to_base))
        self.assertFalse(has_format_spec(practice.to_base))


class DescribeMode(unittest.TestCase):
    def reference(self, mode):
        return "".join(letter if mode >> (8 - i) & 1 else "-" for i, letter in enumerate("rwxrwxrwx"))

    def test_known_modes(self):
        for mode, text in ((0o755, "rwxr-xr-x"), (0o644, "rw-r--r--"), (0o640, "rw-r-----"),
                           (0o777, "rwxrwxrwx"), (0, "---------"), (0o400, "r--------"),
                           (0o001, "--------x"), (0o700, "rwx------"), (0o111, "--x--x--x")):
            self.assertEqual(practice.describe_mode(mode), text, oct(mode))

    def test_every_mode(self):
        for mode in range(512):
            self.assertEqual(practice.describe_mode(mode), self.reference(mode), oct(mode))

    def test_uses_bits(self):
        self.assertTrue(uses_operator(practice.describe_mode, (ast.BitAnd,)),
                        "Test each permission bit with &.")
        self.assertFalse(called_names(practice.describe_mode) & {"oct", "bin", "format", "stat", "filemode"})


class UpdateFlags(unittest.TestCase):
    def test_examples(self):
        for value, on, off, expected in ((0b0101, 0b0010, 0b0100, 3), (0, 0, 0, 0), (7, 0, 0, 7),
                                         (0, 0b1010, 0, 0b1010), (0b1111, 0, 0b0110, 0b1001),
                                         (0b0001, 0b0110, 0b0100, 0b0011), (5, 2, 2, 5),
                                         (0, 4, 4, 0), (2 ** 40, 1, 2 ** 40, 1)):
            self.assertEqual(practice.update_flags(value, on, off), expected, (value, on, off))

    def test_flags_above_64_bits(self):
        keep, set_bit, clear, both = 2 ** 64, 2 ** 67, 2 ** 69, 2 ** 71
        self.assertEqual(practice.update_flags(keep, 0, 0), keep)
        self.assertEqual(practice.update_flags(keep, set_bit, 0), keep | set_bit)
        self.assertEqual(practice.update_flags(keep | clear, 0, clear), keep)
        self.assertEqual(practice.update_flags(keep, set_bit | both, both), keep | set_bit)

    def test_matches_rule_for_many_inputs(self):
        for value in range(0, 32, 3):
            for on in range(0, 32, 5):
                for off in range(0, 32, 7):
                    self.assertEqual(practice.update_flags(value, on, off), (value | on) & ~off)

    def test_never_negative(self):
        self.assertGreaterEqual(practice.update_flags(3, 0, 255), 0)

    def test_uses_bitwise_operators(self):
        self.assertTrue(uses_operator(practice.update_flags, (ast.BitOr, ast.BitAnd, ast.BitXor)),
                        "Use |, & and ~ here.")


class CountBits(unittest.TestCase):
    def test_values(self):
        for n, ones in ((0, 0), (1, 1), (2, 1), (3, 2), (13, 3), (255, 8), (256, 1), (1023, 10),
                        (2 ** 64, 1), (2 ** 64 - 1, 64), (0b10101010, 4)):
            self.assertEqual(practice.count_bits(n), ones, n)

    def test_matches_python(self):
        for n in range(0, 600):
            self.assertEqual(practice.count_bits(n), bin(n).count("1"), n)

    def test_scans_bits(self):
        banned = {"bin", "format", "bit_count", "count", "hex", "oct"}
        self.assertFalse(called_names(practice.count_bits) & banned, "Scan the bits yourself.")


class ToSigned(unittest.TestCase):
    def test_eight_bits(self):
        for value, signed in ((0, 0), (1, 1), (127, 127), (128, -128), (129, -127), (254, -2), (255, -1)):
            self.assertEqual(practice.to_signed(value, 8), signed, value)

    def test_other_widths(self):
        for value, bits, signed in ((1, 1, -1), (0, 1, 0), (3, 2, -1), (1, 2, 1), (2, 2, -2),
                                    (0xFFFF, 16, -1), (0x8000, 16, -32768), (0x7FFF, 16, 32767),
                                    (2 ** 64 - 1, 64, -1), (2 ** 63, 64, -(2 ** 63))):
            self.assertEqual(practice.to_signed(value, bits), signed, (value, bits))

    def test_round_trip_with_mask(self):
        for bits in (4, 8, 12):
            for value in range(2 ** bits):
                self.assertEqual(practice.to_signed(value, bits) & (2 ** bits - 1), value)

    def test_own_conversion(self):
        self.assertFalse(called_names(practice.to_signed) & {"from_bytes", "pack", "unpack", "c_int8"})
        self.assertFalse(any(isinstance(node, (ast.Import, ast.ImportFrom))
                             for node in ast.walk(tree(practice.to_signed))))
