import argparse
import sys
import xml.etree.ElementTree as xml
from pathlib import Path

from .binary import BYTE_ORDER, COMMAND_BYTES, decode_word
from .instructions import LESS, LOAD, OPERAND_BITS, READ, WRITE


MIN_ADDRESS = 0


def execute(binary):
    if len(binary) % COMMAND_BYTES:
        raise ValueError("размер программы должен быть кратен четырём")

    memory = {}
    for address, start in enumerate(range(0, len(binary), COMMAND_BYTES)):
        command = binary[start:start + COMMAND_BYTES]
        memory[address] = int.from_bytes(command, BYTE_ORDER)

    acc = 0
    command_count = len(memory)
    for address in range(command_count):
        opcode, operand = decode_word(memory[address])
        if opcode == LOAD:
            acc = operand
        elif opcode == READ:
            acc = memory.get(operand, 0)
        elif opcode == WRITE:
            memory[operand] = acc
        elif opcode == LESS:
            acc = int(acc < memory.get(operand, 0))
    return memory


def write_dump(memory, start, end, path):
    root = xml.Element("memory")
    for address in range(start, end + 1):
        cell = xml.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))
    xml.indent(root, space="  ")
    xml.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def read_args():
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--range", nargs=2, type=int, required=True,
                        metavar=("START", "END"))
    args = parser.parse_args()
    start, end = args.range
    max_address = (1 << OPERAND_BITS[READ]) - 1
    if not MIN_ADDRESS <= start <= end <= max_address:
        parser.error(
            f"ожидается {MIN_ADDRESS} <= START <= END <= {max_address}"
        )
    return args


def main():
    args = read_args()
    try:
        memory = execute(args.input.read_bytes())
        write_dump(memory, *args.range, args.output)
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")


if __name__ == "__main__":
    main()
