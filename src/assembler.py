import argparse
import re
import sys
from pathlib import Path

from .instructions import LESS, LOAD, OPERAND_BITS, READ, WRITE


RULES = (
    (LOAD, r"acc\s*=\s*([0-9]+)"),
    (READ, r"acc\s*=\s*mem\[\s*([0-9]+)\s*\]"),
    (WRITE, r"mem\[\s*([0-9]+)\s*\]\s*=\s*acc"),
    (LESS, r"acc\s*=\s*acc\s*<\s*mem\[\s*([0-9]+)\s*\]"),
)


def parse_line(text):
    for opcode, rule in RULES:
        match = re.fullmatch(rule, text)
        if match:
            operand = int(match.group(1))
            if operand >= 1 << OPERAND_BITS[opcode]:
                raise ValueError(f"операнд {operand} не помещается в поле B")
            return opcode, operand
    raise ValueError(f"неизвестная команда «{text}»")


def parse_program(text):
    commands = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if line:
            try:
                commands.append(parse_line(line))
            except ValueError as error:
                raise ValueError(f"строка {number}: {error}") from error
    return commands


def read_args():
    parser = argparse.ArgumentParser(description="Ассемблер УВМ.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--test", action="store_true")
    return parser.parse_args()


def main():
    args = read_args()
    try:
        commands = parse_program(args.input.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")

    if args.test:
        for opcode, operand in commands:
            print(f"A={opcode}, B={operand}")


if __name__ == "__main__":
    main()
