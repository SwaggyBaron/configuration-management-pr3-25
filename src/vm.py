"""Unified memory virtual machine and XML dump."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
from src.isa import decode, REG_BITS

WORD_BITS = 32
MEMORY_SIZE = 2**15
MAX_INSTRUCTION = 3
MIN_ADDRESS = 0


def rotate_left(value, count):
    """Rotate an unsigned 32-bit word left by count modulo word size."""
    mask = 2**WORD_BITS - 1
    value &= mask
    count %= WORD_BITS
    return ((value << count) | (value >> (WORD_BITS - count))) & mask


class VM:
    """Byte-addressed instruction stream and integer data cells."""

    def __init__(self, program):
        """Load machine bytes into shared memory starting at address zero."""
        if len(program) > MEMORY_SIZE:
            raise ValueError('Program exceeds memory')
        self.memory = [0] * MEMORY_SIZE
        self.memory[:len(program)] = program
        self.registers = [0] * 2**REG_BITS
        self.end = len(program)

    def address(self, value):
        """Validate an indirect memory address."""
        if not MIN_ADDRESS <= value < MEMORY_SIZE:
            raise ValueError(f'Invalid address: {value}')
        return value

    def execute(self, instruction):
        """Execute a memory or register instruction."""
        op, b, c = instruction.op, instruction.b, instruction.c
        r, m = self.registers, self.memory
        if op == 'load':
            r[c] = b
        elif op == 'read':
            r[b] = m[self.address(r[c])]
        elif op == 'write':
            m[self.address(r[b])] = r[c]
        elif op == 'rol':
            r[c] = rotate_left(r[c], m[b])
        else:
            raise ValueError(f'Unsupported instruction: {op}')

    def run(self):
        """Fetch, decode and execute until the loaded program ends."""
        pc = 0
        while pc < self.end:
            cells = self.memory[pc:min(pc + MAX_INSTRUCTION, self.end)]
            instruction, size = decode(bytes(cells))
            self.execute(instruction)
            pc += size

    def dump(self, path, start, end):
        """Write an inclusive address range as XML."""
        if not MIN_ADDRESS <= start <= end < MEMORY_SIZE:
            raise ValueError('Invalid memory range')
        root = ET.Element('memory', start=str(start), end=str(end))
        for address in range(start, end + 1):
            cell = ET.SubElement(root, 'cell', address=str(address))
            cell.text = str(self.memory[address])
        ET.indent(root)
        ET.ElementTree(root).write(path, encoding='utf-8',
                                   xml_declaration=True)


def main():
    """Execute a binary program and save an XML memory dump."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('program', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = parser.parse_args()
    try:
        vm = VM(args.program.read_bytes())
        vm.run()
        vm.dump(args.output, args.start, args.end)
    except (OSError, ValueError, IndexError) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
