from .instructions import OPERAND_BITS


OPCODE_BITS = 6
COMMAND_BYTES = 4
BYTE_ORDER = "little"


def encode_program(commands):
    binary = bytearray()
    for opcode, operand in commands:
        word = opcode | (operand << OPCODE_BITS)
        binary.extend(word.to_bytes(COMMAND_BYTES, BYTE_ORDER))
    return bytes(binary)


def decode_word(word):
    opcode = word & ((1 << OPCODE_BITS) - 1)
    if opcode not in OPERAND_BITS:
        raise ValueError(f"неизвестный код команды {opcode}")
    mask = (1 << OPERAND_BITS[opcode]) - 1
    operand = (word >> OPCODE_BITS) & mask
    return opcode, operand
