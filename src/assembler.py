"""Command-line CSV assembler."""
import argparse
import csv
from pathlib import Path
from src.isa import encode, parse


def main():
    """Assemble CSV into a binary file and optionally display fields."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    try:
        with args.source.open(encoding='utf-8', newline='') as source:
            program = parse(source)
        chunks = [encode(i) for i in program]
        args.output.write_bytes(b''.join(chunks))
        print(f'Size: {sum(map(len, chunks))} bytes')
        if args.test:
            for instruction, chunk in zip(program, chunks):
                print(instruction.fields())
                print(', '.join(f'0x{byte:02X}' for byte in chunk))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
