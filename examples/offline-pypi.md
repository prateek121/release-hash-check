# Verify a wheel and its PyPI publisher offline

If your team transfers Python wheels into a disconnected environment, save the PyPI provenance document for **each file**. A wheel and a source archive for the same version have different attestations. The example uses the [SBOM Inventory Diff 1.1.0 release](https://github.com/prateek121/sbom-inventory-diff/releases/tag/v1.1.0).

## Prepare on a connected machine

Run the following in a fresh staging directory. These commands download the public wheel and its provenance. They do not install the wheel.

```sh
(
  set -eu
  wheel=sbom_inventory_diff-1.1.0-py3-none-any.whl
  curl -fsSL --proto '=https' "https://github.com/prateek121/sbom-inventory-diff/releases/download/v1.1.0/$wheel" -o "$wheel"
  curl -fsS "https://pypi.org/integrity/sbom-inventory-diff/1.1.0/$wheel/provenance" -o "$wheel.provenance"
)
```

Transfer both files together. On the receiving machine, use a trusted copy of this repository and an independently provisioned [pypi-attestations](https://pypi.org/project/pypi-attestations/) CLI. The example was tested with version 0.0.32. Prepare the verifier and its trust data before disconnecting. Offline mode skips trust metadata updates.

## Check both before installing

From the root of this repository, put the two files in a private directory named `incoming`. Use an approved digest and repository identity from your release policy. The values below apply only to this specific example. Never derive the expected digest or publisher from the two incoming files.

```sh
(
  set -eu
  wheel=incoming/sbom_inventory_diff-1.1.0-py3-none-any.whl
  digest=b973a7c338f8cf860e2a73dfa0be067032bf550291f1dcffc57a95cf5ff799c0
  python3 tool.py "$wheel" "$digest"
  pypi-attestations verify pypi --offline \
    --repository https://github.com/prateek121/sbom-inventory-diff \
    --provenance-file "$wheel.provenance" "$wheel"
)
```

Only proceed when the entire block exits 0. A matching digest checks the bytes against your pin. The second check verifies that the expected repository published the file to PyPI. Neither checks the application’s behavior or establishes that the build is reproducible.

Keep the directory protected from changes. To install this dependency-free CLI in a fresh virtual environment, run `python3 -m pip install --no-index --no-deps incoming/sbom_inventory_diff-1.1.0-py3-none-any.whl`. Run `sbom-inventory-diff --help` to confirm the entry point works. For packages with dependencies, stage and verify the full dependency set.

## If a check fails

| Result | Next step |
| --- | --- |
| Digest mismatch | Stop and compare the exact filename and version with your approved record. |
| Missing provenance | Retrieve the document for that filename using the [PyPI Integrity API](https://docs.pypi.org/api/integrity/). Some files have no attestations. |
| Distribution mismatch | Check whether the document belongs to the source archive or another wheel. |
| Publisher mismatch | Investigate the source of the package and check your policy independently. Keep the original publisher requirement in place. |

For the scope of the publishing claim, see [PyPI publish attestations](https://docs.pypi.org/attestations/publish/v1/).
