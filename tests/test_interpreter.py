import unittest
import xml.etree.ElementTree as xml
from pathlib import Path
from tempfile import TemporaryDirectory

from src.assembler import parse_program
from src.binary import encode_program
from src.interpreter import execute, write_dump


def execute_source(text):
    return execute(encode_program(parse_program(text)))


class InterpreterTests(unittest.TestCase):
    def test_copy_array(self):
        memory = execute_source(Path("examples/copy.asm").read_text())
        self.assertEqual([memory[i] for i in range(100, 103)], [8, 21, 34])
        self.assertEqual([memory[i] for i in range(110, 113)], [8, 21, 34])

    def test_code_and_data_share_memory(self):
        memory = execute_source("acc = mem[0]\nmem[20] = acc")
        self.assertEqual(memory[0], 15)
        self.assertEqual(memory[20], memory[0])

    def test_write_changes_next_instruction(self):
        original = "acc = 615\nmem[2] = acc\nacc = 0\nmem[10] = acc"
        self.assertEqual(execute_source(original)[10], 9)

    def test_dump_includes_both_bounds_and_unwritten_cells(self):
        with TemporaryDirectory() as folder:
            out = Path(folder) / "dump.xml"
            write_dump({100: 42, 102: 17}, 100, 102, out)
            cells = xml.parse(out).getroot().findall("cell")
            self.assertEqual([cell.get("address") for cell in cells],
                             ["100", "101", "102"])
            self.assertEqual([cell.text for cell in cells], ["42", "0", "17"])

    def test_rejects_truncated_command(self):
        with self.assertRaisesRegex(ValueError, "кратен четырём"):
            execute(b"\x00")

    def test_strict_less_than(self):
        memory = execute_source(Path("examples/compare.asm").read_text())
        self.assertEqual([memory[i] for i in range(130, 133)], [1, 0, 0])

    def test_vectors_are_updated_in_place(self):
        cases = (
            ("vector_mixed", [1, 0, 0, 1, 1, 0]),
            ("vector_below", [1, 1, 1, 1, 1, 1]),
            ("vector_at_least", [0, 0, 0, 0, 0, 0]),
        )
        for name, expected in cases:
            with self.subTest(example=name):
                self.check_vector_dump(name, expected)

    def check_vector_dump(self, name, expected):
        memory = execute_source(Path(f"examples/{name}.asm").read_text())
        with TemporaryDirectory() as folder:
            out = Path(folder) / "dump.xml"
            write_dump(memory, 100, 105, out)
            cells = xml.parse(out).getroot().findall("cell")
        expected_cells = dict(zip(range(100, 106), expected))
        actual_cells = {
            int(cell.get("address")): int(cell.text) for cell in cells
        }
        self.assertEqual(actual_cells, expected_cells)
        self.assertEqual(memory[106], 167)
