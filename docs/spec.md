# BrailleFit v0.1.0 specification

Status: accepted for autonomous implementation on 2026-08-27

## Problem and users

Braille producers, libraries, educators, and device users can receive a finished `.brf` file whose line width or page height exceeds a target embosser, paper layout, notetaker, or multiline display. The mismatch is easy to miss before printing or transfer and can clip or distort layout.

BrailleFit checks one BRF against one or more user-declared rectangular profiles and produces evidence that can be reviewed or used in automation.

## Inputs

1. A `.brf` byte stream no larger than 64 MiB.
2. A UTF-8 JSON profile document no larger than 1 MiB:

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

Profile IDs must be unique, non-empty ASCII slugs. Names must be non-empty strings. Dimensions must be positive integers. Unknown fields fail fast so a misspelling cannot silently change a check.

## BRF interpretation

- Content bytes are printable single-byte ASCII (`0x20` through `0x7e`). This admits both uppercase and lowercase ASCII BRF variants while treating every printable byte as one cell.
- `CRLF`, bare `CR`, and bare `LF` each advance one line. `CRLF` counts as one separator.
- Form feed (`0x0c`) starts a new page.
- A terminal line separator does not create a phantom extra line; consecutive separators retain intentional blank lines.
- A terminal form feed does not create a phantom extra page; consecutive form feeds retain intentional blank pages.
- An empty file or any other byte is invalid and reports its actionable location.

These rules check structure only. Character-to-dot meaning is deliberately outside scope because BRF mappings can depend on their originating computer-braille code. Acceptance of a printable byte is not a claim that its dot mapping is correct.

## Processing and outputs

Command:

```text
braillefit check INPUT.brf --profiles PROFILES.json --output REPORT_DIR
```

BrailleFit validates both inputs before creating the output directory. It parses pages and lines, records page and line dimensions, then evaluates every profile independently.

On valid input it writes:

- `report.json`: schema-versioned source statistics, compatibility matrix, and every line/page overflow with exact page/line and excess count.
- `report.html`: a script-free, escaped, semantic report containing the same decision evidence.
- A concise terminal matrix.

Reports contain no timestamp, machine path, or other source of nondeterminism.

## Exit codes and failures

- `0`: the BRF fits every profile.
- `1`: inputs are valid, but at least one profile is incompatible. Reports are still written.
- `2`: CLI usage, input, profile, or output-boundary error. The message names the problem and a user action; no report directory is created for input/profile failures.

The output directory must not already contain files. Existing non-empty directories fail rather than overwrite evidence.

## Non-goals and known limits

- No translation, back-translation, contraction checking, spelling checking, or professional proofreading.
- No reflow, truncation, automatic repair, or file rewriting.
- No direct printer/display discovery, connection, driver, or job submission.
- Profiles model only rectangular cell and line capacity, not margins, interpoint rules, paper mechanics, firmware quirks, graphics, or vendor commands.
- Passing means the parsed dimensions fit the supplied profile, not that a device vendor or braille authority certifies the document.

## Threat boundary

The only assets are local file integrity and reliable output. Abuse cases are oversized files, malformed JSON, invalid bytes, path collisions, and HTML injection through profile names/file names. Controls are bounded reads, strict boundary schemas, no shell evaluation, escaped HTML, no network calls, and fail-fast output collision handling. There are no credentials, authentication, database, telemetry, or external services.

## Acceptance criteria

1. A compatible multi-page BRF yields exit `0` and reports every profile as compatible.
2. Exact-width and exact-height content passes.
3. Width and height overflow yield exit `1`, preserve valid reports, and identify exact locations and excess counts.
4. CRLF, LF, CR, form feeds, blank lines, and terminal separators have tested deterministic semantics.
5. Invalid bytes, empty BRF, malformed/oversized profile input, duplicate IDs, invalid dimensions, and non-empty output directories yield exit `2` with actionable messages.
6. JSON and HTML agree, and hostile labels/file names are escaped in HTML.
7. The wheel builds, installs in a clean environment, and its installed `braillefit` entry point runs the real examples.
8. `uv run python scripts/check.py` is the single local gate and CI runs that exact command.
