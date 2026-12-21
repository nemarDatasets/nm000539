# Conversion code

## Shipped helpers and provenance (close-out, 3 Nov 2026)

Conversion scripts: `code/cv6_conv_lit182.py`.

The conversion helpers are included as the reproducible code used to create this BIDS tree. They use relative paths or the `<DATASET_WORK_ROOT>` placeholder and can be configured through the `R` environment variable.

| file | origin | sha256 | why |
|---|---|---|---|
| `code/b3w3_common.py` | `code/b3w3_common.py` | — | imported by `code/cv6_common.py` |
| `code/o5c_B_common.py` | `code/o5c_B_common.py` | — | imported by `code/cv6_common.py` |

The shipped helper copies are the versions used for this conversion; the dataset files, not a re-run, are the reference.

The dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `mne`, `numpy`, `pandas`, `scipy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

The scripts contain no machine-specific paths. See `PATHS.md` for the portable layout.
