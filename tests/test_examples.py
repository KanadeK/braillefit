from __future__ import annotations

from pathlib import Path

import pytest

from braillefit.brf import assess, parse_brf
from braillefit.model import BRFError, Document
from braillefit.profiles import load_profiles

EXAMPLES = Path(__file__).parents[1] / "examples"


def load_example(name: str) -> Document:
    return parse_brf((EXAMPLES / name).read_bytes())


def test_success_example_fits_every_profile() -> None:
    profiles = load_profiles((EXAMPLES / "profiles.json").read_bytes())

    result = assess(load_example("short-book.brf"), profiles)

    assert result.compatible is True


def test_boundary_example_is_exactly_40_by_9() -> None:
    document = load_example("boundary-40x9.brf")
    profiles = load_profiles((EXAMPLES / "profiles.json").read_bytes())

    result = assess(document, profiles)

    assert document.page_count == 1
    assert document.line_count == 9
    assert document.max_cells == 40
    assert result.compatible is True


def test_height_example_distinguishes_profiles() -> None:
    profiles = load_profiles((EXAMPLES / "profiles.json").read_bytes())

    result = assess(load_example("height-10-lines.brf"), profiles)

    assert result.results[0].compatible is False
    assert result.results[0].findings[0].code == "page_overflow"
    assert result.results[1].compatible is True


def test_invalid_example_is_a_real_failure_path() -> None:
    with pytest.raises(BRFError, match="invalid byte"):
        load_example("invalid-utf8.brf")
