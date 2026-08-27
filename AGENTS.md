# BrailleFit contributor context

## Product boundary

- BrailleFit preflights an existing BRF file against one or more explicit layout profiles.
- It reports compatibility evidence; it never translates, back-translates, repairs, reflows, or embosses braille.
- Treat BRF bytes, profile JSON, file names, and output paths as untrusted boundary input.
- Do not claim linguistic, transcription, or hardware certification.

## Stack and commands

- Python 3.11+ with a standard-library-only runtime.
- Development dependencies and versions are locked by `uv.lock`.
- Run the full local/release gate with `uv run python scripts/check.py`.
- Use `uv run pytest <path>` for focused tests and `uv run ruff format .` for formatting.

## Repository rules

- The authoritative repository path is `D:\我的\GitHub\braillefit`; never treat `D:\我的\GitHub` as this repository.
- Make the smallest change that satisfies a written acceptance criterion.
- Add a failing behavior test before changing product logic.
- Validate only external inputs and fail with an actionable message; do not hide exceptions with broad catches.
- Stage explicit paths. Never use `git add .` or `git add -A` in the outer GitHub directory.
