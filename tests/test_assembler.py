import unittest
from pathlib import Path

from src.assembler import parse_program


EXAMPLE = Path("examples/specification.asm")
EXPECTED = [(39, 563), (15, 458), (18, 269), (51, 210)]


class AssemblerTests(unittest.TestCase):
    def test_specification_fields(self):
        self.assertEqual(parse_program(EXAMPLE.read_text()), EXPECTED)

    def test_blank_lines_and_spacing(self):
        self.assertEqual(parse_program("\n  acc=mem[ 458 ] \n"), [(15, 458)])

    def test_invalid_command_reports_line(self):
        with self.assertRaisesRegex(ValueError, "строка 2"):
            parse_program("acc = 1\nacc = mem[2")

    def test_operand_must_fit_field(self):
        for command in ("acc = 16777216", "acc = mem[33554432]"):
            with self.subTest(command=command), self.assertRaises(ValueError):
                parse_program(command)
