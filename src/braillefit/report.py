"""Build deterministic machine-readable and human-readable reports."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from braillefit import __version__
from braillefit.model import Assessment, OutputError


def build_payload(
    assessment: Assessment,
    *,
    source_name: str,
    source_bytes: int,
) -> dict[str, Any]:
    """Convert an assessment into the versioned JSON report structure."""
    return {
        "schema_version": 1,
        "tool": {"name": "BrailleFit", "version": __version__},
        "source": {
            "name": source_name,
            "bytes": source_bytes,
            "pages": assessment.document.page_count,
            "lines": assessment.document.line_count,
            "max_cells": assessment.document.max_cells,
            "page_layouts": [
                {
                    "page": page.number,
                    "lines": len(page.line_lengths),
                    "max_cells": max(page.line_lengths, default=0),
                }
                for page in assessment.document.pages
            ],
        },
        "overall_compatible": assessment.compatible,
        "profiles": [
            {
                "id": result.profile.id,
                "name": result.profile.name,
                "cells_per_line": result.profile.cells_per_line,
                "lines_per_page": result.profile.lines_per_page,
                "compatible": result.compatible,
                "finding_count": len(result.findings),
                "findings": [finding.as_dict() for finding in result.findings],
            }
            for result in assessment.results
        ],
    }


def render_html(payload: dict[str, Any]) -> str:
    """Render a script-free HTML report with all external values escaped."""
    source = payload["source"]
    profile_rows: list[str] = []
    finding_sections: list[str] = []

    for profile in payload["profiles"]:
        status = "FITS" if profile["compatible"] else "DOES NOT FIT"
        profile_rows.append(
            "<tr>"
            f'<th scope="row">{_escape(profile["id"])}</th>'
            f"<td>{_escape(profile['name'])}</td>"
            f"<td>{profile['cells_per_line']} x {profile['lines_per_page']}</td>"
            f"<td>{status}</td>"
            f"<td>{profile['finding_count']}</td>"
            "</tr>"
        )
        if profile["findings"]:
            items = "".join(f"<li>{_finding_text(finding)}</li>" for finding in profile["findings"])
            finding_sections.append(
                f"<section><h3>{_escape(profile['id'])}</h3><ul>{items}</ul></section>"
            )

    overall = str(payload["overall_compatible"]).lower()
    findings_html = "".join(finding_sections) or "<p>No layout overflows found.</p>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BrailleFit report - {_escape(source["name"])}</title>
<style>
body {{ color: #17202a; background: #fff; font: 1rem/1.5 system-ui, sans-serif;
  margin: 2rem auto; max-width: 70rem; padding: 0 1rem; }}
table {{ border-collapse: collapse; width: 100%; }}
caption {{ font-weight: 700; text-align: left; margin-bottom: .5rem; }}
th, td {{ border: 1px solid #69727d; padding: .5rem; text-align: left; vertical-align: top; }}
thead {{ background: #edf1f5; }}
code {{ background: #edf1f5; padding: .1rem .25rem; }}
</style>
</head>
<body>
<main>
<h1>BrailleFit compatibility report</h1>
<p><strong>Source:</strong> <code>{_escape(source["name"])}</code></p>
<p><strong>Overall compatible:</strong> {overall}</p>
<p>{source["pages"]} pages; {source["lines"]} lines; maximum {source["max_cells"]} cells.</p>
<table>
<caption>Profile compatibility matrix</caption>
<thead><tr><th scope="col">Profile</th><th scope="col">Name</th>
<th scope="col">Cells x lines</th><th scope="col">Result</th>
<th scope="col">Findings</th></tr></thead>
<tbody>{"".join(profile_rows)}</tbody>
</table>
<h2>Layout findings</h2>
{findings_html}
<h2>Interpretation limit</h2>
<p>A pass only means that parsed line and page dimensions fit the supplied rectangular profile.
BrailleFit does not verify translation, contractions, hardware behavior, paper mechanics,
or professional compliance.</p>
</main>
</body>
</html>
"""


def render_terminal(assessment: Assessment, source_name: str) -> str:
    """Render the concise terminal compatibility matrix."""
    lines = [
        (
            f"BRF: {source_name} | {assessment.document.page_count} pages | "
            f"{assessment.document.line_count} lines | max {assessment.document.max_cells} cells"
        ),
        "PROFILE | CAPACITY | RESULT | FINDINGS",
    ]
    for result in assessment.results:
        status = "FITS" if result.compatible else "DOES NOT FIT"
        lines.append(
            f"{result.profile.id} | {result.profile.cells_per_line}x"
            f"{result.profile.lines_per_page} | {status} | {len(result.findings)}"
        )
    return "\n".join(lines)


def write_reports(output: Path, payload: dict[str, Any]) -> None:
    """Write reports without replacing any existing evidence."""
    try:
        if output.exists():
            if not output.is_dir():
                raise OutputError(f"Output path is not a directory: {output}.")
            if any(output.iterdir()):
                raise OutputError(f"Output directory must be empty: {output}.")
        else:
            output.mkdir(parents=True)

        json_text = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        (output / "report.json").write_text(json_text, encoding="utf-8", newline="\n")
        (output / "report.html").write_text(render_html(payload), encoding="utf-8", newline="\n")
    except OSError as error:
        raise OutputError(
            f"Cannot write reports to {output}; check the path and permissions."
        ) from error


def _escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def _finding_text(finding: dict[str, Any]) -> str:
    if finding["code"] == "line_overflow":
        return (
            f"Page {finding['page']}, line {finding['line']}: {finding['actual']} cells; "
            f"limit {finding['limit']} (excess {finding['excess']})."
        )
    return (
        f"Page {finding['page']}: {finding['actual']} lines; "
        f"limit {finding['limit']} (excess {finding['excess']})."
    )
