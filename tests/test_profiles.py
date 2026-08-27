from __future__ import annotations

import json

import pytest

import braillefit.profiles as profiles_module
from braillefit.model import ProfileError
from braillefit.profiles import load_profiles


def profile_bytes(**overrides: object) -> bytes:
    profile: dict[str, object] = {
        "id": "display-40x9",
        "name": "Example display",
        "cells_per_line": 40,
        "lines_per_page": 9,
    }
    profile.update(overrides)
    return json.dumps({"schema_version": 1, "profiles": [profile]}).encode()


def test_load_profiles() -> None:
    profiles = load_profiles(profile_bytes())

    assert len(profiles) == 1
    assert profiles[0].id == "display-40x9"
    assert profiles[0].cells_per_line == 40
    assert profiles[0].lines_per_page == 9


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (b"not json", "valid UTF-8 JSON"),
        (b"{}", "schema_version"),
        (b'{"schema_version":2,"profiles":[]}', "schema_version must be 1"),
        (b'{"schema_version":1,"profiles":[]}', "at least one profile"),
        (profile_bytes(cells_per_line=0), "cells_per_line must be a positive integer"),
        (profile_bytes(lines_per_page=True), "lines_per_page must be a positive integer"),
        (profile_bytes(id="Not a slug"), "ASCII slug"),
        (profile_bytes(name=""), "name must be a non-empty string"),
        (profile_bytes(extra="typo"), "unknown field"),
    ],
)
def test_invalid_profile_documents_fail_fast(payload: bytes, message: str) -> None:
    with pytest.raises(ProfileError, match=message):
        load_profiles(payload)


def test_duplicate_profile_ids_fail() -> None:
    item = json.loads(profile_bytes())["profiles"][0]
    payload = json.dumps({"schema_version": 1, "profiles": [item, item]}).encode()

    with pytest.raises(ProfileError, match="duplicate profile id"):
        load_profiles(payload)


def test_profile_size_limit_is_enforced(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(profiles_module, "MAX_PROFILE_BYTES", 3)

    with pytest.raises(ProfileError, match="larger than the 3-byte limit"):
        load_profiles(b"1234")
