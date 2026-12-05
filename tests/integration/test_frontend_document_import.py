"""Drive import review and insertion with real Streamlit, FastAPI, and SQLite.

AppTest substitutes the browser file chooser and OCR inference. Frontend HTTP
calls use an in-process TestClient; form submission, insertion, and report
saving exercise the application code without a separate server process.
"""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from documentation_assistant.backend.api import documents
from documentation_assistant.backend.schemas.documents import ExtractedDocument
from documentation_assistant.frontend import api_client, document_import, reports
from tests.integration.test_frontend_reports import backend_for_ui as _backend_for_ui

backend_for_ui = _backend_for_ui
APP_PATH = Path(reports.__file__).with_name("app.py")


def click(app, label):
    """Submit the named form action and complete its reruns."""
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception, app.exception


@pytest.fixture
def importer(backend_for_ui, monkeypatch):
    """Bridge raw-byte uploads to the backend; keep all report storage real."""

    def request(method, url, **kwargs):
        """Route frontend requests through the temporary FastAPI test client."""
        kwargs.pop("timeout", None)
        response = backend_for_ui.request(method, httpx.URL(url).path, **kwargs)
        return httpx.Response(
            response.status_code,
            content=response.content,
            headers=response.headers,
            request=httpx.Request(method, url),
        )

    status = httpx.Response(
        200, json={"models": []}, request=httpx.Request("GET", "http://local/api/tags")
    )
    monkeypatch.setattr(
        api_client,
        "_get_http_client",
        Mock(return_value=Mock(request=request, get=Mock(return_value=status))),
    )
    recognize = Mock(return_value=ExtractedDocument(text="Raw extracted text", pages=1))
    monkeypatch.setattr(documents, "extract_document", recognize)

    def upload(label, *, key, **kwargs):
        """Provide upload size and bytes through the uploader's session-state key."""
        document_import.st.session_state[key] = SimpleNamespace(
            size=9, getvalue=lambda: b"%PDF-data"
        )

    monkeypatch.setattr(document_import.st, "file_uploader", upload)
    return recognize


@pytest.mark.parametrize(
    "mode, expected",
    [
        ("Append", "Existing notes\n\nCorrected transcription"),
        ("Replace", "Corrected transcription"),
    ],
)
def test_reviewed_import_preserves_details_and_saves_only_on_manual_action(
    backend_for_ui, importer, mode, expected
):
    """Keep pending details through review and persist text only on explicit save."""
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.text_area(key="notes_new_report_0").set_value("Existing notes")
    next(field for field in app.text_input if field.label == "Student name").set_value(
        "Synthetic Student"
    )
    click(app, "Import document")
    assert app.text_area(key="notes_new_report_0").value == "Existing notes"
    assert (
        next(field for field in app.text_input if field.label == "Student name").value
        == "Synthetic Student"
    )
    click(app, "Extract text")
    assert backend_for_ui.get("/reports").json() == []
    next(
        field for field in app.text_area if field.label == "Review extracted text"
    ).set_value("Corrected transcription")
    next(field for field in app.radio if field.label == "Insert mode").set_value(mode)
    click(app, "Insert into Session Notes")
    assert app.text_area(key="notes_new_report_0").value == expected
    assert (
        next(field for field in app.text_input if field.label == "Student name").value
        == "Synthetic Student"
    )
    assert backend_for_ui.get("/reports").json() == []
    click(app, "Written by hand")
    report = app.session_state["report"]
    assert report["notes"] == expected
    assert report["metadata"]["student_name"] == "Synthetic Student"
    assert not any(key.startswith("document_import_") for key in app.session_state)


def test_oversized_combined_notes_are_preserved_for_correction(
    backend_for_ui, importer
):
    """Keep existing notes editable when appending would exceed their limit."""
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.text_area(key="notes_new_report_0").set_value("a" * 3990)
    click(app, "Import document")
    click(app, "Extract text")
    click(app, "Insert into Session Notes")
    assert app.text_area(key="notes_new_report_0").value == "a" * 3990
    assert any("4,000" in message.value for message in app.error)
    assert backend_for_ui.get("/reports").json() == []
    click(app, "Close import")
    assert app.text_area(key="notes_new_report_0").value == "a" * 3990


def test_import_into_existing_draft_waits_for_save_and_keeps_same_report(
    backend_for_ui, importer
):
    """Reviewing/importing text does not bypass the existing draft's save boundary."""
    original = backend_for_ui.post(
        "/reports/manual", json={"notes": "Original notes"}
    ).json()
    app = AppTest.from_file(str(APP_PATH), default_timeout=15).run()
    app.session_state["report"] = original
    app.run()
    click(app, "Back to notes")
    click(app, "Import document")
    click(app, "Extract text")
    click(app, "Insert into Session Notes")
    current = backend_for_ui.get(f"/reports/{original['report_id']}").json()
    assert current["notes"] == "Original notes"
    assert current["revision"] == original["revision"]
    click(app, "Save notes")
    assert app.session_state["report"]["report_id"] == original["report_id"]
    assert (
        app.session_state["report"]["notes"] == "Original notes\n\nRaw extracted text"
    )
    assert app.session_state["report"]["revision"] == original["revision"] + 1
    assert not any(key.startswith("document_import_") for key in app.session_state)
