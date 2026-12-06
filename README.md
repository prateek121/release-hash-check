# Release Hash Check

Check a release file against a digest obtained through a trusted channel. A match exits 0.

## Use in CI or automation

From the repository root, run the bundled example:

```sh
python3 tool.py examples/sample.txt ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

Expected result:

```text
SHA-256 verified.
```

## Usage details

Verify a downloaded release against an expected SHA-256 digest before using it. The checker streams one local regular file and prints a short pass or mismatch result suitable for scripts.

## Try it

```sh
python3 tool.py examples/sample.txt ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
```

This prints `SHA-256 verified.` and exits 0. Use a copy of the sample with an extra byte and the same digest to see a mismatch and exit 1. An unreadable file or malformed expected digest returns 2.

## Using it for a release

Supply exactly 64 hexadecimal digits from a trusted release manifest. Verify the manifest's signature or obtain the expected digest through a trusted independent channel. A matching digest establishes that the file matches the supplied value. It does not identify the publisher or assess the software's behavior.

No dependencies beyond Python 3. Run `python3 -m unittest -v` for the regression suite.
