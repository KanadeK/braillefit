"""BrailleFit command-line interface."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from braillefit import __version__
from braillefit.brf import MAX_BRF_BYTES, assess, parse_brf
from braillefit.model import BrailleFitError, BRFError, ProfileError
from braillefit.profiles import MAX_PROFILE_BYTES, load_profiles
from braillefit.report import build_payload, render_terminal, write_reports


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)

    try:
        brf_path = Path(args.input)
        profile_path = Path(args.profiles)
        brf_data = _read_limited(brf_path, MAX_BRF_BYTES, "BRF", BRFError)
        profile_data = _read_limited(
            profile_path,
            MAX_PROFILE_BYTES,
            "profile document",
            ProfileError,
        )
        document = parse_brf(brf_data)
        profiles = load_profiles(profile_data)
        assessment = assess(document, profiles)
        payload = build_payload(
            assessment,
            source_name=brf_path.name,
            source_bytes=len(brf_data),
        )
        output = Path(args.output)
        write_reports(output, payload)
    except BrailleFitError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    print(render_terminal(assessment, brf_path.name))
    print(f"Reports: {output / 'report.json'} | {output / 'report.html'}")
    return 0 if assessment.compatible else 1


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="braillefit",
        description="Preflight finished BRF layouts against device profiles.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check", help="check one BRF against profile JSON")
    check.add_argument("input", help="path to the BRF file")
    check.add_argument("--profiles", required=True, help="path to profile JSON")
    check.add_argument("--output", required=True, help="new or empty report directory")
    return parser


def _read_limited(
    path: Path,
    limit: int,
    label: str,
    error_type: type[BrailleFitError],
) -> bytes:
    try:
        with path.open("rb") as stream:
            return stream.read(limit + 1)
    except OSError as error:
        raise error_type(
            f"Cannot read {label} at {path}; check the path and permissions."
        ) from error
