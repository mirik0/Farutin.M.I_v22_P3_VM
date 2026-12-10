OPCODE_BITS = 6
COMMAND_BYTES = 4
BYTE_ORDER = "little"


def encode_program(commands):
    binary = bytearray()
    for opcode, operand in commands:
        word = opcode | (operand << OPCODE_BITS)
        binary.extend(word.to_bytes(COMMAND_BYTES, BYTE_ORDER))
    return bytes(binary)
