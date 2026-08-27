"""Parse BRF structure and compare it with rectangular device profiles."""

from __future__ import annotations

from braillefit.model import (
    Assessment,
    BRFError,
    Document,
    Finding,
    Page,
    Profile,
    ProfileResult,
)

MAX_BRF_BYTES = 64 * 1024 * 1024
_CR = 0x0D
_LF = 0x0A
_FF = 0x0C


def parse_brf(data: bytes) -> Document:
    """Parse layout-significant BRF bytes without interpreting braille meaning."""
    if not data:
        raise BRFError("BRF is empty; provide a non-empty Braille ASCII file.")
    if len(data) > MAX_BRF_BYTES:
        raise BRFError(
            f"BRF is larger than the {MAX_BRF_BYTES}-byte limit; split the file into volumes."
        )

    for offset, value in enumerate(data, start=1):
        if not (0x20 <= value <= 0x7E or value in {_CR, _LF, _FF}):
            raise BRFError(
                f"BRF contains invalid byte 0x{value:02x} at byte {offset}; "
                "use printable ASCII bytes 0x20-0x7e plus CR, LF, and FF."
            )

    pages: list[Page] = []
    lines: list[int] = []
    current_length = 0
    index = 0

    while index < len(data):
        value = data[index]
        if value == _CR:
            lines.append(current_length)
            current_length = 0
            if index + 1 < len(data) and data[index + 1] == _LF:
                index += 1
        elif value == _LF:
            lines.append(current_length)
            current_length = 0
        elif value == _FF:
            if current_length:
                lines.append(current_length)
            pages.append(Page(number=len(pages) + 1, line_lengths=tuple(lines)))
            lines = []
            current_length = 0
        else:
            current_length += 1
        index += 1

    if data[-1] != _FF:
        if current_length:
            lines.append(current_length)
        pages.append(Page(number=len(pages) + 1, line_lengths=tuple(lines)))

    return Document(pages=tuple(pages))


def assess(document: Document, profiles: tuple[Profile, ...]) -> Assessment:
    """Evaluate every parsed page against every supplied profile."""
    results: list[ProfileResult] = []
    for profile in profiles:
        findings: list[Finding] = []
        for page in document.pages:
            for line_number, actual in enumerate(page.line_lengths, start=1):
                if actual > profile.cells_per_line:
                    findings.append(
                        Finding(
                            code="line_overflow",
                            page=page.number,
                            line=line_number,
                            actual=actual,
                            limit=profile.cells_per_line,
                        )
                    )
            if len(page.line_lengths) > profile.lines_per_page:
                findings.append(
                    Finding(
                        code="page_overflow",
                        page=page.number,
                        line=None,
                        actual=len(page.line_lengths),
                        limit=profile.lines_per_page,
                    )
                )
        results.append(ProfileResult(profile=profile, findings=tuple(findings)))

    return Assessment(document=document, results=tuple(results))
