# Portable paths in `code/`

The conversion scripts use relative paths and the `R` environment variable. Set `R` to `<CAMPAIGN_ROOT>` (or a local campaign directory) when re-running a conversion.

| file | line | path as written | what it is / what to use |
|---|---|---|---|
| `code/cv6_common.py` | 14 | `<CAMPAIGN_ROOT>` | campaign root, configurable with `R` |
| `code/cv6_conv_lit182.py` | 20 | `harness/cv6_conv_lit182.py` | shipped here as `code/cv6_conv_lit182.py` |
| `code/b3w3_common.py` | 5 | `<CAMPAIGN_ROOT>` | campaign root, configurable with `R` |
| `code/o5c_B_common.py` | 12 | `<CAMPAIGN_ROOT>` | campaign root, configurable with `R` |
