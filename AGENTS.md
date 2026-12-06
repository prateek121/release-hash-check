# Contributor guide

Check a release file against a digest obtained through a trusted channel. A match exits 0.

Run `python3 -m unittest discover -v` from the repository root. The README’s first command exercises the public CLI with synthetic data and exits 0. Preserve the documented exit codes and output formats when changing the CLI. Use synthetic fixtures in tests.
