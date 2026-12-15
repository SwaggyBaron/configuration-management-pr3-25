"""Tests of CSV parsing and specification fields."""
import unittest
from pathlib import Path
from src.isa import parse

ROOT = Path(__file__).resolve().parents[1]


class IsaTests(unittest.TestCase):
    """Check the four official examples and invalid input."""

    def test_fields(self):
        """Match every field in the specification."""
        with (ROOT / 'examples/spec.csv').open() as source:
            actual = [tuple(i.fields().values()) for i in parse(source)]
        self.assertEqual(actual, [(10, 435, 0), (23, 2, 7),
                                  (7, 7, 2), (13, 983, 12)])

    def test_invalid(self):
        """Reject invalid mnemonics, widths and row lengths."""
        for row in ['bad,1,2', 'load,8192,0', 'read,16,0',
                    'write,0,-1', 'rol,1']:
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse([row])

    def test_bytes(self):
        """Compare all official byte sequences and round-trip decoding."""
        from src.isa import encode, decode
        expected = ['6a3600', '570e', 'e704', 'ed7ac0']
        with (ROOT / 'examples/spec.csv').open() as source:
            for instruction, hex_value in zip(parse(source), expected):
                data = encode(instruction)
                self.assertEqual(data, bytes.fromhex(hex_value))
                self.assertEqual(decode(data), (instruction, len(data)))
