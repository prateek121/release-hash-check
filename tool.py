"""Verify a local regular file against an expected SHA-256 digest."""
import argparse
import hashlib
import os
import re
import stat
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("sha256", help="expected digest as 64 hexadecimal digits")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-fA-F0-9]{64}", args.sha256):
        parser.error("expected digest must be 64 hexadecimal digits")
    digest = hashlib.sha256()
    try:
        if not stat.S_ISREG(os.stat(args.file).st_mode):
            raise ValueError
        with open(args.file, "rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
    except (OSError, ValueError):
        print("Cannot read a regular file.", file=sys.stderr)
        return 2
    if digest.hexdigest() != args.sha256.lower():
        print("SHA-256 mismatch.")
        return 1
    print("SHA-256 verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
