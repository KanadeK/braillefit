"""Data exchanged between BrailleFit's input, analysis, and report layers."""

from __future__ import annotations

from dataclasses import dataclass


class BrailleFitError(ValueError):
    """Base class for actionable user-facing errors."""


class BRFError(BrailleFitError):
    """The BRF input cannot be checked."""


class ProfileError(BrailleFitError):
    """The profile document cannot be used."""


class OutputError(BrailleFitError):
    """The requested report destination cannot be used."""


@dataclass(frozen=True, slots=True)
class Page:
    number: int
    line_lengths: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Document:
    pages: tuple[Page, ...]

    @property
    def page_count(self) -> int:
        return len(self.pages)

    @property
    def line_count(self) -> int:
        return sum(len(page.line_lengths) for page in self.pages)

    @property
    def max_cells(self) -> int:
        return max(
            (line for page in self.pages for line in page.line_lengths),
            default=0,
        )


@dataclass(frozen=True, slots=True)
class Profile:
    id: str
    name: str
    cells_per_line: int
    lines_per_page: int


@dataclass(frozen=True, slots=True)
class Finding:
    code: str
    page: int
    line: int | None
    actual: int
    limit: int

    @property
    def excess(self) -> int:
        return self.actual - self.limit

    def as_dict(self) -> dict[str, str | int | None]:
        return {
            "code": self.code,
            "page": self.page,
            "line": self.line,
            "actual": self.actual,
            "limit": self.limit,
            "excess": self.excess,
        }


@dataclass(frozen=True, slots=True)
class ProfileResult:
    profile: Profile
    findings: tuple[Finding, ...]

    @property
    def compatible(self) -> bool:
        return not self.findings


@dataclass(frozen=True, slots=True)
class Assessment:
    document: Document
    results: tuple[ProfileResult, ...]

    @property
    def compatible(self) -> bool:
        return all(result.compatible for result in self.results)
