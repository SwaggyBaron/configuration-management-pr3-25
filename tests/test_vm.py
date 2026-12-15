"""End-to-end tests for the unified memory VM."""
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from src.isa import encode, parse
from src.vm import VM

ROOT = Path(__file__).resolve().parents[1]


def execute_example(name):
    """Assemble and execute an example from disk."""
    with (ROOT / 'examples' / name).open() as source:
        vm = VM(b''.join(map(encode, parse(source))))
    vm.run()
    return vm


class VMTests(unittest.TestCase):
    """Verify memory operations and XML output."""

    def test_copy(self):
        """Copy an array and retain the original."""
        vm = execute_example('copy.csv')
        self.assertEqual(vm.memory[1000:1003], [11, 22, 33])
        self.assertEqual(vm.memory[1100:1103], [11, 22, 33])

    def test_dump(self):
        """Check inclusive XML range and cell values."""
        vm = execute_example('copy.csv')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'dump.xml'
            vm.dump(path, 1100, 1102)
            root = ET.parse(path).getroot()
            self.assertEqual([c.text for c in root], ['11', '22', '33'])
            self.assertEqual(root[0].get('address'), '1100')

    def test_alu(self):
        """Verify wraparound and saving the result in memory."""
        vm = execute_example('alu.csv')
        self.assertEqual(vm.memory[1100], 2147483649)

    def test_rotation(self):
        """Verify zero, full-word and oversized shift counts."""
        from src.vm import rotate_left
        self.assertEqual(rotate_left(1, 0), 1)
        self.assertEqual(rotate_left(1, 32), 1)
        self.assertEqual(rotate_left(1, 33), 2)
        self.assertEqual(rotate_left(0x80000000, 1), 1)

    def test_vectors(self):
        """Verify three nine-element vector tasks against fixed results."""
        expected = [
            [1, 4, 12, 32, 80, 192, 448, 1024, 2304],
            [2147483649, 1073741825, 3758096384, 2415919104,
             1476395008, 872415232, 503316480, 285212672, 159383552],
            [0, 2, 8, 32, 128, 512, 2048, 8192, 32768],
        ]
        for index, values in enumerate(expected, 1):
            with self.subTest(index=index):
                vm = execute_example(f'vector{index}.csv')
                self.assertEqual(vm.memory[1100:1109], values)
