import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).with_name("tool.py")), *args],
                              capture_output=True, text=True)

    def input_file(self, data):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "input"
        path.write_bytes(data)
        return str(path)

    def test_standard_vector(self):
        expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertEqual(self.run_tool(self.input_file(b"abc"), expected.upper()).returncode, 0)

    def test_multiple_chunks(self):
        import hashlib
        data = bytes(range(256)) * 4200
        self.assertEqual(self.run_tool(self.input_file(data), hashlib.sha256(data).hexdigest()).returncode, 0)

    def test_mismatch(self):
        self.assertEqual(self.run_tool(self.input_file(b"abc"), "0" * 64).returncode, 1)

    def test_bad_inputs(self):
        path = self.input_file(b"")
        self.assertEqual(self.run_tool(path, "g" * 64).returncode, 2)
        self.assertEqual(self.run_tool(path + "_missing", "0" * 64).returncode, 2)
        self.assertEqual(self.run_tool(str(Path(path).parent), "0" * 64).returncode, 2)
