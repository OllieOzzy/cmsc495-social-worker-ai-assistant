"""Exercise streamed uploads and PDF parsing without Ollama or a report write."""

from io import BytesIO
from unittest.mock import Mock

import pytest
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

from documentation_assistant.backend.api import documents
from documentation_assistant.backend.db.connection import connect
from documentation_assistant.backend.db.users import create_user, set_user_active
from documentation_assistant.backend.main import create_app
from documentation_assistant.backend.ocr import worker
from documentation_assistant.backend.ocr.service import DocumentError
from documentation_assistant.backend.schemas.documents import ExtractedDocument
from tests.auth_helpers import AuthenticatedTestClient as TestClient
from tests.integration.test_user_management_api import PASSWORD, encoded_password


@pytest.fixture
def api(monkeypatch, tmp_path):
    monkeypatch.setenv("DAP_DB_PATH", str(tmp_path / "documents.db"))
    with TestClient(create_app()) as client:
        yield client


def test_upload_returns_review_text_without_saving_a_report(api, monkeypatch):
    extract = Mock(return_value=ExtractedDocument(text="Review this text.", pages=1))
    monkeypatch.setattr(documents, "extract_document", extract)
    response = api.post("/documents/extract-text", content=b"%PDF-bytes")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {"text": "Review this text.", "pages": 1, "warnings": []}
    extract.assert_called_once_with(b"%PDF-bytes")
    with connect(api.app.state.database_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM report_drafts").fetchone() == (
            0,
        )


def test_unauthenticated_extraction_never_runs_worker(api, monkeypatch):
    """The authentication dependency rejects raw uploads before recognition."""
    extract = Mock()
    monkeypatch.setattr(documents, "extract_document", extract)
    response = api.post(
        "/documents/extract-text", content=b"%PDF-bytes", headers={"Authorization": ""}
    )
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    extract.assert_not_called()


@pytest.mark.parametrize("revocation", ["logout", "expire", "deactivate"])
def test_regular_user_extraction_rechecks_session_before_returning_preview(
    api, monkeypatch, revocation
):
    """Both roles can extract, but a revoked initiating token receives no private text."""
    path = api.app.state.database_path
    user = create_user(
        path,
        username="ocr-user",
        display_name="OCR User",
        password_hash=encoded_password(),
    )
    login = api.post(
        "/auth/login", json={"username": user.username, "password": PASSWORD}
    ).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    document = ExtractedDocument(text="Private transcription", pages=1)
    monkeypatch.setattr(documents, "extract_document", Mock(return_value=document))
    assert (
        api.post(
            "/documents/extract-text", content=b"%PDF-bytes", headers=headers
        ).status_code
        == 200
    )

    def revoked_during_recognition(data):
        if revocation == "logout":
            api.post("/auth/logout", headers=headers).raise_for_status()
        elif revocation == "deactivate":
            set_user_active(
                path, user.user_id, is_active=False, actor_id=api.account.user_id
            )
        else:
            with connect(path) as connection:
                connection.execute(
                    "UPDATE user_sessions SET created_at = 0, expires_at = 1 WHERE user_id = ?",
                    (str(user.user_id),),
                )
        return document

    monkeypatch.setattr(documents, "extract_document", revoked_during_recognition)
    response = api.post(
        "/documents/extract-text", content=b"%PDF-bytes", headers=headers
    )
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    assert "Private transcription" not in response.text
    assert not api.app.state.ocr_lock.locked()


def test_chunked_upload_limit_does_not_run_ocr(api, monkeypatch):
    extract = Mock()
    monkeypatch.setattr(documents, "extract_document", extract)
    monkeypatch.setattr(documents, "MAX_UPLOAD_BYTES", 8)
    response = api.post("/documents/extract-text", content=iter([b"%PDF-", b"too big"]))
    assert response.status_code == 413
    assert response.headers["cache-control"] == "no-store"
    extract.assert_not_called()


def test_busy_worker_returns_retry_and_failed_worker_releases_slot(api, monkeypatch):
    lock = api.app.state.ocr_lock
    lock.acquire()
    response = api.post("/documents/extract-text", content=b"%PDF-bytes")
    assert response.status_code == 429
    assert response.headers["retry-after"] == "3"
    lock.release()
    monkeypatch.setattr(
        documents, "extract_document", Mock(side_effect=DocumentError("Timeout", 504))
    )
    assert api.post("/documents/extract-text", content=b"%PDF-bytes").status_code == 504
    assert not lock.locked()
    monkeypatch.setattr(
        documents,
        "extract_document",
        Mock(return_value=ExtractedDocument(text="Recovered", pages=1)),
    )
    assert api.post("/documents/extract-text", content=b"%PDF-bytes").status_code == 200


def make_pdf(pages=2):
    """Generate a synthetic PDF whose rendered pages are recognized in sequence."""
    output = BytesIO()
    canvas = Canvas(output)
    for index in range(pages):
        canvas.drawString(40, 740, f"Synthetic page {index + 1}")
        canvas.showPage()
    canvas.save()
    return output.getvalue()


def test_pdf_pages_keep_order_and_warn_on_blank_pages(monkeypatch):
    recognize = Mock(side_effect=["First page.", ""])
    monkeypatch.setattr(worker, "_recognize", recognize)
    result = worker.extract_pages(make_pdf())
    assert result.text == "First page."
    assert result.pages == 2
    assert result.warnings == ["No text detected on page 2."]
    assert recognize.call_count == 2


def test_long_and_encrypted_pdfs_rejected_before_recognition(monkeypatch):
    recognize = Mock()
    monkeypatch.setattr(worker, "_recognize", recognize)
    with pytest.raises(ValueError, match="page limit"):
        worker.extract_pages(make_pdf(6))
    writer = PdfWriter()
    writer.append(PdfReader(BytesIO(make_pdf(1))))
    writer.encrypt("synthetic-password")
    encrypted = BytesIO()
    writer.write(encrypted)
    with pytest.raises(ValueError, match="Encrypted"):
        worker.extract_pages(encrypted.getvalue())
    recognize.assert_not_called()
