"""Protect existing notes and browser state across import actions."""

from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

from documentation_assistant.frontend import document_import as view


class RerunRequested(Exception):
    """Stop rendering at the same point as Streamlit's rerun."""


@pytest.fixture
def ui(monkeypatch):
    """Provide isolated widget state and stop handlers at Streamlit reruns."""
    widget = MagicMock()
    widget.session_state = {}
    widget.rerun.side_effect = RerunRequested
    monkeypatch.setattr(view, "st", widget)
    return widget


@pytest.mark.parametrize(
    "existing, reviewed, mode, expected",
    [
        ("Old", "New", "Append", "Old\n\nNew"),
        ("Old", "New", "Replace", "New"),
        ("", "New", "Append", "New"),
    ],
)
def test_combine_notes_is_explicit(existing, reviewed, mode, expected):
    """Honor Append and Replace, including insertion into an empty notes field."""
    assert view.combine_notes(existing, reviewed, mode) == expected


@pytest.mark.parametrize(
    "existing, reviewed", [("Old", " "), ("a" * 3999, "more"), ("", "a" * 4001)]
)
def test_invalid_import_does_not_silently_truncate(existing, reviewed):
    """Reject blank or oversized text instead of accepting a partial import."""
    with pytest.raises(ValueError):
        view.combine_notes(existing, reviewed, "Append")


def test_insertion_uses_reviewed_text_and_applies_it_on_next_render(ui):
    """Queue the corrected preview for insertion before recreating the notes widget."""
    prefix = "document_import_example"
    ui.session_state.update(
        {
            f"{prefix}_upload": SimpleNamespace(size=3, getvalue=lambda: b"png"),
            f"{prefix}_fingerprint": sha256(b"png").hexdigest(),
            f"{prefix}_review_1": "Corrected transcription",
            f"{prefix}_revision": 1,
            f"{prefix}_mode": "Append",
            f"{prefix}_result": {"text": "Raw transcription"},
            "notes": "Existing",
        }
    )
    with pytest.raises(RerunRequested):
        view.handle_document_import("insert", "example", "Existing")
    assert ui.session_state["notes"] == "Existing"
    view.apply_pending_import("example", "notes")
    assert ui.session_state["notes"] == "Existing\n\nCorrected transcription"
    assert f"{prefix}_result" not in ui.session_state
    assert f"{prefix}_pending" not in ui.session_state


def test_changed_document_cannot_insert_previous_preview(ui):
    """Require another extraction when the selected document's bytes change."""
    ui.session_state["document_import_example_upload"] = SimpleNamespace(
        size=3, getvalue=lambda: b"new"
    )
    ui.session_state["document_import_example_fingerprint"] = "old"
    assert view.handle_document_import("insert", "example", "Existing") is True
    assert "document_import_example_pending" not in ui.session_state
    ui.error.assert_called_once()


def test_extraction_sends_only_document_bytes_and_never_saves_report(ui, monkeypatch):
    """Request a preview through the extraction endpoint without a report write."""
    ui.session_state["document_import_example_upload"] = SimpleNamespace(
        size=3, getvalue=lambda: b"png"
    )
    request = Mock(return_value={"text": "Extracted", "pages": 1, "warnings": []})
    monkeypatch.setattr(view, "request_api", request)
    with pytest.raises(RerunRequested):
        view.handle_document_import("extract", "example", "Existing")
    request.assert_called_once_with(
        "POST", "/documents/extract-text", content=b"png", timeout=135
    )
    assert ui.session_state["document_import_example_result"]["text"] == "Extracted"


def test_clear_import_keeps_notes_and_metadata(ui):
    """Clear transient import state while preserving unrelated form values."""
    ui.session_state.update(
        {
            "document_import_example_result": "private",
            "notes": "Keep",
            "student": "Keep",
        }
    )
    view.clear_document_import()
    assert ui.session_state == {"notes": "Keep", "student": "Keep"}
