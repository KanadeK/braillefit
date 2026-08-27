from __future__ import annotations

import pytest

import braillefit.brf as brf_module
from braillefit.brf import assess, parse_brf
from braillefit.model import BRFError, Profile


def test_parse_mixed_line_endings_and_pages() -> None:
    document = parse_brf(b"ABC\r\nDE\fF\rG\n")

    assert [page.line_lengths for page in document.pages] == [(3, 2), (1, 1)]
    assert document.page_count == 2
    assert document.line_count == 4
    assert document.max_cells == 3


def test_terminal_separators_do_not_create_phantom_lines_or_pages() -> None:
    document = parse_brf(b"A\n\n\fB\f")

    assert [page.line_lengths for page in document.pages] == [(1, 0), (1,)]


def test_exact_dimensions_fit() -> None:
    document = parse_brf(b"ABC\nDEF")
    profile = Profile("exact", "Exact 3 by 2", cells_per_line=3, lines_per_page=2)

    result = assess(document, (profile,)).results[0]

    assert result.compatible is True
    assert result.findings == ()


def test_width_and_height_overflow_report_exact_locations() -> None:
    document = parse_brf(b"ABCD\nE\nF")
    profile = Profile("small", "Small 3 by 2", cells_per_line=3, lines_per_page=2)

    result = assess(document, (profile,)).results[0]

    assert result.compatible is False
    assert [finding.as_dict() for finding in result.findings] == [
        {
            "code": "line_overflow",
            "page": 1,
            "line": 1,
            "actual": 4,
            "limit": 3,
            "excess": 1,
        },
        {
            "code": "page_overflow",
            "page": 1,
            "line": None,
            "actual": 3,
            "limit": 2,
            "excess": 1,
        },
    ]


@pytest.mark.parametrize("payload", [b"", b"A\tB", b"A\x7f"])
def test_invalid_brf_is_actionable(payload: bytes) -> None:
    with pytest.raises(BRFError) as error:
        parse_brf(payload)

    assert "ASCII" in str(error.value)


def test_invalid_byte_reports_offset_and_value() -> None:
    with pytest.raises(BRFError, match=r"0x7f.*byte 2"):
        parse_brf(b"A\x7f")


def test_uppercase_and_lowercase_ascii_variants_are_accepted() -> None:
    document = parse_brf(b"ABC\nabc")

    assert document.pages[0].line_lengths == (3, 3)


def test_brf_size_limit_is_enforced(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(brf_module, "MAX_BRF_BYTES", 3)

    with pytest.raises(BRFError, match="larger than the 3-byte limit"):
        parse_brf(b"ABCD")
