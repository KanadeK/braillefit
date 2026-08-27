from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from braillefit.cli import main


def write_profiles(path: Path, *, name: str = "Example", cells: int = 40, lines: int = 25) -> None:
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "profiles": [
                    {
                        "id": "example",
                        "name": name,
                        "cells_per_line": cells,
                        "lines_per_page": lines,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )


def run_cli(
    capsys: pytest.CaptureFixture[str], *arguments: str
) -> subprocess.CompletedProcess[str]:
    return_code = main(arguments)
    captured = capsys.readouterr()
    return subprocess.CompletedProcess(
        args=list(arguments),
        returncode=return_code,
        stdout=captured.out,
        stderr=captured.err,
    )


def test_compatible_file_exits_zero_and_writes_reports(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "book.brf"
    source.write_bytes(b"ABC\nDEF")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles, cells=3, lines=2)
    output = tmp_path / "reports"

    result = run_cli(
        capsys,
        "check",
        str(source),
        "--profiles",
        str(profiles),
        "--output",
        str(output),
    )

    assert result.returncode == 0, result.stderr
    assert "FITS" in result.stdout
    assert "example" in result.stdout
    assert (output / "report.json").is_file()
    assert (output / "report.html").is_file()
    assert (
        json.loads((output / "report.json").read_text(encoding="utf-8"))["overall_compatible"]
        is True
    )


def test_incompatible_file_exits_one_but_preserves_evidence(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "book.brf"
    source.write_bytes(b"ABCD\nE\nF")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles, cells=3, lines=2)
    output = tmp_path / "reports"

    result = run_cli(
        capsys,
        "check",
        str(source),
        "--profiles",
        str(profiles),
        "--output",
        str(output),
    )

    assert result.returncode == 1, result.stderr
    assert "DOES NOT FIT" in result.stdout
    payload = json.loads((output / "report.json").read_text(encoding="utf-8"))
    assert [finding["code"] for finding in payload["profiles"][0]["findings"]] == [
        "line_overflow",
        "page_overflow",
    ]


def test_invalid_brf_exits_two_without_creating_reports(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "invalid.brf"
    source.write_bytes(b"A\tB")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles)
    output = tmp_path / "reports"

    result = run_cli(
        capsys,
        "check",
        str(source),
        "--profiles",
        str(profiles),
        "--output",
        str(output),
    )

    assert result.returncode == 2
    assert "invalid byte" in result.stderr
    assert "printable ASCII" in result.stderr
    assert not output.exists()


def test_missing_input_is_actionable(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles)

    result = run_cli(
        capsys,
        "check",
        str(tmp_path / "missing.brf"),
        "--profiles",
        str(profiles),
        "--output",
        str(tmp_path / "reports"),
    )

    assert result.returncode == 2
    assert "Cannot read BRF" in result.stderr
    assert "path and permissions" in result.stderr


def test_external_names_are_escaped_in_html(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "book&draft.brf"
    source.write_bytes(b"A")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles, name="<script>alert(1)</script>", cells=1, lines=1)
    output = tmp_path / "reports"

    result = run_cli(
        capsys,
        "check",
        str(source),
        "--profiles",
        str(profiles),
        "--output",
        str(output),
    )

    assert result.returncode == 0, result.stderr
    html = (output / "report.html").read_text(encoding="utf-8")
    assert "<script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_nonempty_output_is_preserved(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = tmp_path / "book.brf"
    source.write_bytes(b"A")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles)
    output = tmp_path / "reports"
    output.mkdir()
    marker = output / "keep.txt"
    marker.write_text("keep", encoding="utf-8")

    result = run_cli(
        capsys,
        "check",
        str(source),
        "--profiles",
        str(profiles),
        "--output",
        str(output),
    )

    assert result.returncode == 2
    assert "must be empty" in result.stderr
    assert marker.read_text(encoding="utf-8") == "keep"


def test_python_module_entrypoint_runs_real_check(tmp_path: Path) -> None:
    source = tmp_path / "book.brf"
    source.write_bytes(b"ABC")
    profiles = tmp_path / "profiles.json"
    write_profiles(profiles, cells=3, lines=1)
    output = tmp_path / "reports"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "braillefit",
            "check",
            str(source),
            "--profiles",
            str(profiles),
            "--output",
            str(output),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "FITS" in result.stdout
    assert (output / "report.json").is_file()
