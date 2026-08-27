# Contributing

BrailleFit intentionally stays small: it preflights layout and does not translate, edit, or drive hardware. Please discuss requests that cross that boundary in an issue before implementing them.

## Local workflow

1. Install [uv 0.11.20](https://docs.astral.sh/uv/).
2. Add or change a focused behavior test first.
3. Run that test with `uv run --locked pytest <test-path> --no-cov`.
4. Run the complete gate before opening a pull request:

```console
uv run --locked python scripts/check.py
```

Do not weaken assertions or skip a failing gate. Keep runtime dependencies at zero unless the product cannot meet a written requirement without one.
