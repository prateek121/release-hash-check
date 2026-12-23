"""Exercise an exact release asset lookup and a reproducible wheel demonstration."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DIGEST = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


class ChecksumTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.manifest = self.folder / "SHA256SUMS"
        self.file = self.folder / "build 1.zip"
        self.file.write_bytes(b"abc")

    def verify(self, expected, *extra):
        run = subprocess.run([sys.executable, str(ROOT / "tool.py"), str(self.file),
                              *extra, "--checksums", str(self.manifest)],
                             cwd=self.folder, text=True, capture_output=True, timeout=10)
        self.assertEqual(run.returncode, expected, run.stderr)
        if expected == 2:
            self.assertTrue(run.stderr)
            self.assertFalse(run.stdout)
        else:
            self.assertEqual(run.stdout, "SHA-256 verified.\n" if expected == 0
                             else "SHA-256 mismatch.\n")

    def test_exact_name_binary_marker_and_spaces(self):
        other = "0" * 64
        self.manifest.write_bytes(
            f"{other}  build 1.zip.sig\r\n{DIGEST.upper()} *build 1.zip\r\n".encode()
        )
        self.verify(0)
        self.file.write_bytes(b"abd")
        self.verify(1)

    def test_ambiguous_or_malformed_manifest(self):
        entry = DIGEST + "  build 1.zip\n"
        for content in ("", entry * 2, entry + "0" * 64 + " *build 1.zip\n",
                        entry + "malformed\n", entry + DIGEST + "  ../other\n",
                        entry + DIGEST + "  dir\\file\n", entry + DIGEST + "  /other\n",
                        entry.upper(), entry.rstrip() + ".sig\n", "z" * 64 + "  build 1.zip\n"):
            with self.subTest(content=content):
                self.manifest.write_text(content)
                self.verify(2)

    def test_bad_input_is_distinct_from_mismatch(self):
        self.verify(2)
        self.manifest.write_bytes(b"\xff")
        self.verify(2)
        self.manifest.write_text(DIGEST + "  build 1.zip\n")
        self.verify(2, DIGEST)
        self.file.unlink()
        self.verify(2)

    def test_wheel_demo(self):
        run = subprocess.run([sys.executable, str(ROOT / "examples" / "check_wheel.py")],
                             cwd=self.folder, text=True, capture_output=True, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual(run.stdout.splitlines(), ["original: SHA-256 verified. (exit 0)",
                                                  "changed: SHA-256 mismatch. (exit 1)"])
