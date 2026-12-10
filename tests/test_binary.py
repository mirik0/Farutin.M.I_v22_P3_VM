import unittest
from pathlib import Path

from src.assembler import parse_program
from src.binary import encode_program


class BinaryTests(unittest.TestCase):
    def test_exact_bytes_from_specification(self):
        text = Path("examples/specification.asm").read_text()
        expected = bytes.fromhex("E7 8C 00 00 8F 72 00 00 "
                                 "52 43 00 00 B3 34 00 00")
        self.assertEqual(encode_program(parse_program(text)), expected)

    def test_high_operand_bits(self):
        text = "acc = 16777215\nacc = mem[33554431]"
        expected = bytes.fromhex("E7 FF FF 3F CF FF FF 7F")
        self.assertEqual(encode_program(parse_program(text)), expected)
