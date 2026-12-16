from __future__ import annotations

from pathlib import Path

import pytest

from video_buddy.concepts import fuzzy_match, slugify
from video_buddy.workspace import Workspace, WorkspaceOverrides


@pytest.mark.parametrize(
    "raw",
    [
        "Claude Code Review",
        "  GPT-6.3 Astra + C++  ",
        "Finder__Verifier---Consensus!",
        "123_alpha_beta",
        "a/b:c?d*e",
    ],
)
def test_slugify_invariants(raw: str) -> None:
    slug = slugify(raw)
    assert slug == slug.lower()
    assert not slug.startswith("-")
    assert not slug.endswith("-")
    assert "--" not in slug
    assert " " not in slug
    assert "_" not in slug
    # Idempotence invariant
    assert slugify(slug) == slug


def test_fuzzy_match_invariants() -> None:
    candidates = ["Code Review", "Leaf Function", "Spatial Audit"]
    assert fuzzy_match("code review", candidates) == "Code Review"
    assert fuzzy_match("CODE REVIEW", candidates) == "Code Review"
    assert fuzzy_match("completely unrelated quantum topology", candidates) is None
    assert fuzzy_match("anything", []) is None


def test_workspace_resolve_path_invariants(tmp_path: Path) -> None:
    ws = Workspace.resolve(root=tmp_path / "ws", xdg_cache_home=tmp_path / "cache")
    assert ws.root.is_absolute()
    assert ws.intermediates.parent == ws.root
    assert ws.notes.parent == ws.root
    assert ws.media.parent == ws.notes
    assert ws.draft_note("abc").name == "note_abc.md"
    assert ws.video_json("abc").parent == ws.intermediates

    custom_notes = tmp_path / "custom-notes"
    ws_override = Workspace.resolve(
        root=tmp_path / "ws2",
        overrides=WorkspaceOverrides(notes=custom_notes),
        xdg_cache_home=tmp_path / "cache",
    )
    assert ws_override.notes == custom_notes.resolve()
    assert ws_override.media == (custom_notes / "media").resolve()
