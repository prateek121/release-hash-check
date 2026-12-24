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

## Check an asset against SHA256SUMS

For releases with several files, use the checksum list directly. The checker selects the exact filename, so `sample.txt.sig` cannot stand in for `sample.txt`. Try the included two-entry list.

```sh
python3 tool.py examples/sample.txt --checksums examples/SHA256SUMS
```

Supply either the digest or `--checksums`. A supported UTF-8 list contains one SHA-256 digest per line, followed by two spaces or a space and `*`, then a flat filename. Spaces inside filenames work. The checker uses the case-sensitive basename of the file you chose. It never opens files named by the list. Missing matches, duplicate entries, malformed lines, paths and escaped filenames cause exit 2. Only exit 0 should let a deployment proceed.

## See a changed Python wheel get rejected

```sh
python3 examples/check_wheel.py
```

The example creates two data-only Python wheels in a temporary directory. Both have the same filename and version. A one-byte change in the bundled notice produces a different wheel, even though each archive has its own matching internal file records. The CLI checks each one against the same digest committed in [examples/SHA256SUMS](examples/SHA256SUMS). No downloads or installations are needed.

```text
original: SHA-256 verified. (exit 0)
changed: SHA-256 mismatch. (exit 1)
```

The example itself exits 0 when both results match expectations.

## Establish trust before deployment

1. Choose the exact project, version and platform you intend to deploy. Verify the publisher's signed checksum list against a key or identity your team already trusts, or use a digest pinned in an independently reviewed release record.
2. Keep that verified record separate from the downloaded asset. Anyone who can replace both a release file and an unauthenticated checksum list can make the two agree.
3. Check the file in a directory where other processes cannot replace it between verification and use. For Python dependency installs, [pip's hash-checking mode](https://pip.pypa.io/en/stable/topics/secure-installs/) can enforce locally pinned hashes for the full dependency set.

The checker verifies the file bytes against the supplied digest. It cannot authenticate the publisher, verify a signature or evaluate software behavior.

For disconnected Python deployments, [verify a wheel and its PyPI publisher offline](examples/offline-pypi.md). The example pairs a GitHub release file with its matching PyPI provenance document and checks both before installation.

Requires Python 3.8+ and its standard library. Run `python3 -m unittest discover -v` for the regression suite.
