"""Load and validate external BrailleFit profile documents."""

from __future__ import annotations

import json
import re
from typing import Any

from braillefit.model import Profile, ProfileError

MAX_PROFILE_BYTES = 1024 * 1024
_PROFILE_FIELDS = {"id", "name", "cells_per_line", "lines_per_page"}
_PROFILE_ID = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}\Z", re.ASCII)


def load_profiles(data: bytes) -> tuple[Profile, ...]:
    """Parse a schema-versioned UTF-8 profile document."""
    if len(data) > MAX_PROFILE_BYTES:
        raise ProfileError(
            f"Profile document is larger than the {MAX_PROFILE_BYTES}-byte limit; "
            "remove unused profiles."
        )

    try:
        text = data.decode("utf-8")
        raw: Any = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ProfileError(
            "Profile document must be valid UTF-8 JSON; fix its encoding or JSON syntax."
        ) from error

    if not isinstance(raw, dict):
        raise ProfileError(
            "Profile document must be a JSON object with schema_version and profiles."
        )
    unknown_root = set(raw) - {"schema_version", "profiles"}
    if unknown_root:
        raise ProfileError(f"Profile document has unknown field: {sorted(unknown_root)[0]}.")
    if "schema_version" not in raw:
        raise ProfileError("Profile document is missing schema_version; set it to 1.")
    if type(raw["schema_version"]) is not int or raw["schema_version"] != 1:
        raise ProfileError("Profile document schema_version must be 1.")
    if "profiles" not in raw:
        raise ProfileError("Profile document is missing profiles.")
    if not isinstance(raw["profiles"], list) or not raw["profiles"]:
        raise ProfileError("Profile document must contain at least one profile.")

    profiles: list[Profile] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(raw["profiles"], start=1):
        if not isinstance(item, dict):
            raise ProfileError(f"Profile {index} must be a JSON object.")
        unknown = set(item) - _PROFILE_FIELDS
        if unknown:
            raise ProfileError(f"Profile {index} has unknown field: {sorted(unknown)[0]}.")
        missing = _PROFILE_FIELDS - set(item)
        if missing:
            raise ProfileError(f"Profile {index} is missing field: {sorted(missing)[0]}.")

        profile_id = item["id"]
        if not isinstance(profile_id, str) or not _PROFILE_ID.fullmatch(profile_id):
            raise ProfileError(
                f"Profile {index} id must be an ASCII slug of 1-64 lowercase letters, "
                "digits, dots, dashes, or underscores."
            )
        if profile_id in seen_ids:
            raise ProfileError(f"Profile document has duplicate profile id: {profile_id}.")

        name = item["name"]
        if not isinstance(name, str) or not name.strip():
            raise ProfileError(f"Profile {index} name must be a non-empty string.")

        cells_per_line = _positive_integer(item["cells_per_line"], index, "cells_per_line")
        lines_per_page = _positive_integer(item["lines_per_page"], index, "lines_per_page")

        profiles.append(
            Profile(
                id=profile_id,
                name=name,
                cells_per_line=cells_per_line,
                lines_per_page=lines_per_page,
            )
        )
        seen_ids.add(profile_id)

    return tuple(profiles)


def _positive_integer(value: object, index: int, field: str) -> int:
    if type(value) is not int or value <= 0:
        raise ProfileError(f"Profile {index} {field} must be a positive integer.")
    return value
