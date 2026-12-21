# BrailleFit

[![CI](https://github.com/KanadeK/braillefit/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/braillefit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/KanadeK/braillefit)](https://github.com/KanadeK/braillefit/releases/latest)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

**Know whether a finished BRF braille file fits each target layout before you print or transfer it.**

BRF files carry fixed line and page layout. A file prepared for a larger page or display can clip or distort on a smaller target. BrailleFit reads the real BRF bytes, compares every page with multiple explicit profiles, and writes an exact compatibility matrix as JSON and accessible, script-free HTML.

```text
BRF: short-book.brf | 1 pages | 3 lines | max 22 cells
PROFILE | CAPACITY | RESULT | FINDINGS
display-40x9 | 40x9 | FITS | 0
embossed-page-40x25 | 40x25 | FITS | 0
```

It does not translate or rewrite braille. That narrow boundary makes the result easy to inspect and safe to place before an existing transcription or embossing workflow.

## Who it is for

- Braille producers checking a received `.brf` before embossing.
- Libraries and educators preparing files for displays with different line counts.
- Accessibility teams that need deterministic evidence in CI or batch workflows.
- Device users who know their target's cells-per-line and lines-per-page limits.

## Install

Python 3.11 or newer is required. The v0.1.0 wheel has no runtime dependencies and is attached to the GitHub Release.

```console
uv tool install https://github.com/KanadeK/braillefit/releases/download/v0.1.0/braillefit-0.1.0-py3-none-any.whl
```

Without `uv`, install the same wheel in an activated virtual environment:

```console
python -m pip install https://github.com/KanadeK/braillefit/releases/download/v0.1.0/braillefit-0.1.0-py3-none-any.whl
```

BrailleFit is not published on PyPI in v0.1.0; use the GitHub Release URL above.

## 60-second quick start

Clone the tagged examples, then run the installed command:

```console
git clone --depth 1 --branch v0.1.0 https://github.com/KanadeK/braillefit.git
cd braillefit
braillefit check examples/short-book.brf --profiles examples/profiles.json --output demo-report
```

Open `demo-report/report.html` in your preferred browser or inspect `demo-report/report.json`. A compatible file exits `0`.

## Input and output

A profile file names one or more rectangular targets:

```json
{
  "schema_version": 1,
  "profiles": [
    {
      "id": "display-40x9",
      "name": "Example 40-cell by 9-line display",
      "cells_per_line": 40,
      "lines_per_page": 9
    }
  ]
}
```

For each profile, `report.json` records the dimensions, compatibility decision, and every overflow. This excerpt is from a 10-line file checked against a 9-line profile:

```json
{
  "code": "page_overflow",
  "page": 1,
  "line": null,
  "actual": 10,
  "limit": 9,
  "excess": 1
}
```

Both reports are deterministic: they contain no timestamps or machine-specific paths.

## Real examples and exit codes

Use a fresh output directory for each command.

| Behavior | Command | Exit |
| --- | --- | ---: |
| Success | `braillefit check examples/short-book.brf --profiles examples/profiles.json --output report-success` | 0 |
| Exact 40 x 9 boundary | `braillefit check examples/boundary-40x9.brf --profiles examples/profiles.json --output report-boundary` | 0 |
| Valid file that exceeds one profile | `braillefit check examples/height-10-lines.brf --profiles examples/profiles.json --output report-overflow` | 1 |
| Invalid UTF-8/multibyte content | `braillefit check examples/invalid-utf8.brf --profiles examples/profiles.json --output report-invalid` | 2 |

- `0`: fits every supplied profile.
- `1`: valid inputs, but at least one layout does not fit; reports are written.
- `2`: usage, input, profile, or output error; the message includes a corrective action.

## BRF handling

BrailleFit accepts printable single-byte ASCII (`0x20`-`0x7e`) because real BRFs can use uppercase or lowercase ASCII representations. CRLF, bare CR, and bare LF each advance one line; form feed advances one page. Terminal separators do not invent an extra blank line or page, while consecutive separators retain intentional blank lines/pages.

The file limit is 64 MiB and the profile-document limit is 1 MiB. Input stays local; BrailleFit has no network, telemetry, credential, printer, or device access.

## Known limitations

- A pass means only that parsed cell and line counts fit the supplied rectangular profile.
- BrailleFit does not verify translation, contractions, spelling, character-to-dot mappings, language rules, or professional transcription quality.
- It does not model margins, interpoint rules, paper mechanics, tactile graphics, firmware quirks, vendor commands, or non-rectangular layouts.
- It does not discover devices, submit print jobs, reflow, truncate, repair, or rewrite the source.
- BRF is an unofficial format. Verify profile dimensions against current device and production documentation.

## Troubleshooting

**`invalid byte 0x.. at byte ...`** — Export as single-byte ASCII BRF. UTF-8 braille patterns, tabs, DEL, and binary printer commands are outside v0.1.0.

**`Output directory must be empty`** — Choose a new directory or move the previous evidence elsewhere. BrailleFit never overwrites an existing report.

**The command exits 1 but reports exist** — This is the expected layout-incompatibility path. Open the HTML report and use the page/line locations to review the source or correct the target profile.

**A device still rejects a passing file** — The profile covers only cells and lines. Check the device manual for encoding, margins, duplex/interpoint, paper, firmware, and transfer requirements.

## Develop and verify

The lockfile fixes all development dependencies. The single release gate is also the only CI command:

```console
uv run --locked python scripts/check.py
```

It checks formatting, lint, strict types, the dependency audit, all unit/integration/example tests, distribution builds, a clean wheel install, and the installed `braillefit` entry point on success, boundary, incompatibility, and invalid-input examples.

See [the selection evidence](docs/research-and-selection.md), [the exact v0.1.0 specification](docs/spec.md), and [CONTRIBUTING.md](CONTRIBUTING.md). BrailleFit is available under the [MITNC-1.0](LICENSE).
