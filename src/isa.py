"""Instruction layout and CSV parsing for variant 25."""
import csv
from dataclasses import dataclass

LAYOUT = {'load': (10, 13, 3), 'read': (23, 4, 2),
          'write': (7, 4, 2), 'rol': (13, 15, 3)}
OP_BITS = 5
REG_BITS = 4
FIELD_COUNT = 3
MIN_FIELD = 0


@dataclass(frozen=True)
class Instruction:
    """Intermediate representation of one instruction."""

    op: str
    b: int
    c: int

    def __post_init__(self):
        """Validate unsigned fields against the instruction layout."""
        if self.op not in LAYOUT:
            raise ValueError(f'Unknown instruction: {self.op}')
        _, width, _ = LAYOUT[self.op]
        if not (MIN_FIELD <= self.b < 2**width
                and MIN_FIELD <= self.c < 2**REG_BITS):
            raise ValueError(f'Field out of range: {self}')

    def fields(self):
        """Return specification fields A, B and C."""
        return {'A': LAYOUT[self.op][0], 'B': self.b, 'C': self.c}


def parse(source):
    """Parse CSV rows into validated instructions."""
    result = []
    for number, row in enumerate(csv.reader(source, strict=True), 1):
        if not row or not any(cell.strip() for cell in row):
            continue
        try:
            if len(row) != FIELD_COUNT:
                raise ValueError('Expected mnemonic,B,C')
            op, b, c = (cell.strip() for cell in row)
            result.append(Instruction(op, int(b, 10), int(c, 10)))
        except ValueError as exc:
            raise ValueError(f'Line {number}: {exc}') from exc
    return result


def encode(instruction):
    """Pack fields into little-endian machine bytes."""
    opcode, width, size = LAYOUT[instruction.op]
    word = opcode | (instruction.b << OP_BITS)
    word |= instruction.c << (OP_BITS + width)
    return word.to_bytes(size, 'little')


def decode(data):
    """Decode one instruction from the beginning of a byte sequence."""
    if not data:
        raise ValueError('Missing instruction')
    opcode = data[0] & (2**OP_BITS - 1)
    for op, (code, width, size) in LAYOUT.items():
        if code == opcode:
            break
    else:
        raise ValueError(f'Unknown opcode: {opcode}')
    if len(data) < size:
        raise ValueError('Truncated instruction')
    word = int.from_bytes(data[:size], 'little')
    b = (word >> OP_BITS) & (2**width - 1)
    c = (word >> (OP_BITS + width)) & (2**REG_BITS - 1)
    if word >> (OP_BITS + width + REG_BITS):
        raise ValueError('Nonzero reserved bits')
    return Instruction(op, b, c), size
