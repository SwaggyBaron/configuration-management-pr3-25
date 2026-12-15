"""Command-line CSV assembler."""
import argparse
import csv
from pathlib import Path
from src.isa import parse


def main():
    """Read source and display intermediate fields."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    try:
        with args.source.open(encoding='utf-8', newline='') as source:
            program = parse(source)
        if args.test:
            for instruction in program:
                print(instruction.fields())
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
