"""Verify a local regular file against an expected SHA-256 digest."""
import argparse
import hashlib
import os
import re
import stat
import sys


def open_for_hashing(path, flags):
    return os.open(path, flags | getattr(os, "O_NONBLOCK", 0))


def manifest_digest(path, filename):
    """Select one exact basename without opening any names from the manifest."""
    entries = {}
    with open(path, encoding="utf-8", opener=open_for_hashing) as manifest:
        if not stat.S_ISREG(os.fstat(manifest.fileno()).st_mode):
            raise ValueError("expected a regular checksum file")
        for number, line in enumerate(manifest, start=1):
            if line == "\n":
                continue
            match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *]([^/\\\x00-\x1f\x7f]+)", line.rstrip("\n"))
            if not match or match[2] in (".", ".."):
                raise ValueError(f"invalid checksum entry at line {number}")
            digest, name = match.groups()
            if name in entries:
                raise ValueError(f"duplicate checksum filename at line {number}")
            entries[name] = digest
    if filename not in entries:
        raise ValueError("no checksum for this filename")
    return entries[filename]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    expected = parser.add_mutually_exclusive_group(required=True)
    expected.add_argument("sha256", nargs="?", help="expected digest as 64 hexadecimal digits")
    expected.add_argument("--checksums", metavar="SHA256SUMS",
                          help="look up the file's exact basename in a trusted checksum list")
    args = parser.parse_args()
    if args.checksums is not None:
        try:
            wanted = manifest_digest(args.checksums, os.path.basename(args.file))
        except (OSError, UnicodeError):
            parser.error("cannot read a UTF-8 checksum file")
        except ValueError as error:
            parser.error(str(error))
    elif not re.fullmatch(r"[a-fA-F0-9]{64}", args.sha256):
        parser.error("expected digest must be 64 hexadecimal digits")
    else:
        wanted = args.sha256
    digest = hashlib.sha256()
    try:
        with open(args.file, "rb", opener=open_for_hashing) as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise ValueError
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
    except (OSError, ValueError):
        print("Cannot read a regular file.", file=sys.stderr)
        return 2
    if digest.hexdigest() != wanted.lower():
        print("SHA-256 mismatch.")
        return 1
    print("SHA-256 verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
