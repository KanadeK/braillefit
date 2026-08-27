from __future__ import annotations

import json
from pathlib import Path

import pytest

from braillefit.brf import assess, parse_brf
from braillefit.model import Assessment, OutputError, Profile
from braillefit.report import build_payload, render_html, write_reports


def sample_assessment() -> Assessment:
    document = parse_brf(b"ABCD\nE\nF")
    profiles = (
        Profile("large", "Large layout", 40, 25),
        Profile("small", "Small layout", 3, 2),
    )
    return assess(document, profiles)


def test_payload_contains_source_matrix_and_exact_findings() -> None:
    payload = build_payload(sample_assessment(), source_name="sample.brf", source_bytes=8)

    assert payload["schema_version"] == 1
    assert payload["source"] == {
        "name": "sample.brf",
        "bytes": 8,
        "pages": 1,
        "lines": 3,
        "max_cells": 4,
        "page_layouts": [{"page": 1, "lines": 3, "max_cells": 4}],
    }
    assert payload["overall_compatible"] is False
    assert payload["profiles"][0]["compatible"] is True
    assert payload["profiles"][1]["findings"][0]["code"] == "line_overflow"


def test_html_escapes_external_names() -> None:
    assessment = assess(
        parse_brf(b"A"),
        (Profile("safe-id", "<script>alert(1)</script>", 1, 1),),
    )
    payload = build_payload(assessment, source_name="<book>.brf", source_bytes=1)

    html = render_html(payload)

    assert "<script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "&lt;book&gt;.brf" in html


def test_reports_are_deterministic_and_agree(tmp_path: Path) -> None:
    payload = build_payload(sample_assessment(), source_name="sample.brf", source_bytes=8)
    first = tmp_path / "first"
    second = tmp_path / "second"

    write_reports(first, payload)
    write_reports(second, payload)

    assert (first / "report.json").read_bytes() == (second / "report.json").read_bytes()
    assert (first / "report.html").read_bytes() == (second / "report.html").read_bytes()
    loaded = json.loads((first / "report.json").read_text(encoding="utf-8"))
    assert (
        str(loaded["overall_compatible"]).lower()
        in (first / "report.html").read_text(encoding="utf-8").lower()
    )


def test_nonempty_output_directory_is_never_overwritten(tmp_path: Path) -> None:
    output = tmp_path / "reports"
    output.mkdir()
    marker = output / "keep.txt"
    marker.write_text("keep", encoding="utf-8")

    with pytest.raises(OutputError, match="must be empty"):
        write_reports(
            output,
            build_payload(sample_assessment(), source_name="sample.brf", source_bytes=8),
        )

    assert marker.read_text(encoding="utf-8") == "keep"
