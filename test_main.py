"""Gate tests for the snack-heist entry: a whole 1024x1024 PNG <= 1 MiB."""

import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main  # noqa: E402


class TestEntry(unittest.TestCase):
    def render(self, directory, name="entry.png"):
        path = os.path.join(directory, name)
        size = main.write_png(main.draw(), path)
        with open(path, "rb") as fh:
            data = fh.read()
        return size, data

    def test_png_signature_and_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, data = self.render(tmp)
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(data[12:16], b"IHDR")
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (1024, 1024))

    def test_within_one_mib_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            size, data = self.render(tmp)
        self.assertEqual(size, len(data))
        self.assertLessEqual(size, 1_048_576)

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, first = self.render(tmp, "a.png")
            _, second = self.render(tmp, "b.png")
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
