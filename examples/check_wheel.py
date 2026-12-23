"""Compare two harmless data-only wheels with one pre-recorded release digest."""
import base64
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo


HERE = Path(__file__).resolve().parent
NAME = "demo_bundle-1.0-py3-none-any.whl"
INFO = "demo_bundle-1.0.dist-info"


def build(path, content):
    files = {
        "demo_bundle/notice.txt": content,
        INFO + "/METADATA": b"Metadata-Version: 2.1\nName: demo-bundle\nVersion: 1.0\n\n",
        INFO + "/WHEEL": (b"Wheel-Version: 1.0\nGenerator: offline-demo\n"
                          b"Root-Is-Purelib: true\nTag: py3-none-any\n\n"),
    }
    rows = []
    for name, data in files.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
        rows.append(f"{name},sha256={digest.decode('ascii')},{len(data)}\n")
    rows.append(INFO + "/RECORD,,\n")
    files[INFO + "/RECORD"] = "".join(rows).encode("ascii")
    with ZipFile(path, "x") as wheel:
        for name, data in files.items():
            # Fix timestamps, permissions and host OS so the sample is reproducible.
            entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            wheel.writestr(entry, data)


def main():
    with tempfile.TemporaryDirectory() as folder:
        for label, data, expected in (("original", b"release A\n", 0),
                                      ("changed", b"release B\n", 1)):
            path = Path(folder) / label / NAME
            path.parent.mkdir()
            build(path, data)
            result = subprocess.run([sys.executable, str(HERE.parent / "tool.py"), str(path),
                                     "--checksums", str(HERE / "SHA256SUMS")],
                                    stdout=subprocess.PIPE, text=True)
            print(f"{label}: {result.stdout.strip()} (exit {result.returncode})")
            if result.returncode != expected:
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
