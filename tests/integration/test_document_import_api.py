"""Exercise streamed uploads and PDF parsing without Ollama or a report write."""

from io import BytesIO
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen.canvas import Canvas

from documentation_assistant.backend.api import documents
from documentation_assistant.backend.db.connection import connect
from documentation_assistant.backend.main import create_app
from documentation_assistant.backend.ocr import worker
from documentation_assistant.backend.ocr.service import DocumentError
from documentation_assistant.backend.schemas.documents import ExtractedDocument


@pytest.fixture
def api(monkeypatch, tmp_path):
    """Start the API with temporary SQLite storage for each extraction test."""
    monkeypatch.setenv("DAP_DB_PATH", str(tmp_path / "documents.db"))
    with TestClient(create_app()) as client:
        yield client


def test_upload_returns_review_text_without_saving_a_report(api, monkeypatch):
    """Return an uncached preview while keeping report storage empty."""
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


def test_chunked_upload_limit_does_not_run_ocr(api, monkeypatch):
    """Reject a streamed body as soon as its accumulated bytes exceed the limit."""
    extract = Mock()
    monkeypatch.setattr(documents, "extract_document", extract)
    monkeypatch.setattr(documents, "MAX_UPLOAD_BYTES", 8)
    response = api.post("/documents/extract-text", content=iter([b"%PDF-", b"too big"]))
    assert response.status_code == 413
    assert response.headers["cache-control"] == "no-store"
    extract.assert_not_called()


def test_busy_worker_returns_retry_and_failed_worker_releases_slot(api, monkeypatch):
    """Signal a busy worker and allow another extraction after a worker failure."""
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
    """Build a multi-page PDF for parsing and mocked-recognition checks."""
    output = BytesIO()
    canvas = Canvas(output)
    for index in range(pages):
        canvas.drawString(40, 740, f"Synthetic page {index + 1}")
        canvas.showPage()
    canvas.save()
    return output.getvalue()


def test_pdf_pages_keep_order_and_warn_on_blank_pages(monkeypatch):
    """Render every page and retain blank-page warnings with mocked recognition."""
    recognize = Mock(side_effect=["First page.", ""])
    monkeypatch.setattr(worker, "_recognize", recognize)
    result = worker.extract_pages(make_pdf())
    assert result.text == "First page."
    assert result.pages == 2
    assert result.warnings == ["No text detected on page 2."]
    assert recognize.call_count == 2


def test_long_and_encrypted_pdfs_rejected_before_recognition(monkeypatch):
    """Reject unsupported PDFs before invoking the recognition engine."""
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
