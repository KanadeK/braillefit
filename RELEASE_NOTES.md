# BrailleFit v0.1.0

BrailleFit preflights a finished BRF braille file against multiple cells-per-line and lines-per-page profiles, then writes exact compatibility evidence as JSON and accessible HTML.

## Install

```console
uv tool install https://github.com/KanadeK/braillefit/releases/download/v0.1.0/braillefit-0.1.0-py3-none-any.whl
```

## Quick check

```console
braillefit check examples/short-book.brf --profiles examples/profiles.json --output demo-report
```

The Release includes a universal Python wheel and source archive. Python 3.11 or newer is required. See the README for examples, exit codes, known limits, and troubleshooting.
