"""Verify safe worker boundaries and recognition failures without loading models."""

import subprocess
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from PIL import Image

from documentation_assistant.backend.ocr import service, worker
from documentation_assistant.backend.schemas.documents import ExtractedDocument


@pytest.mark.parametrize("data, status", [(b"", 422), (b"<html>fake.png</html>", 415)])
def test_invalid_signatures_never_start_worker(monkeypatch, data, status):
    """Reject empty or unsupported inputs before starting a child process."""
    run = Mock()
    monkeypatch.setattr(service.subprocess, "run", run)
    with pytest.raises(service.DocumentError) as exc:
        service.extract_document(data)
    assert exc.value.status_code == status
    run.assert_not_called()


def test_upload_size_checked_before_worker(monkeypatch):
    """Enforce the byte limit before attempting document parsing."""
    monkeypatch.setattr(service, "MAX_UPLOAD_BYTES", 4)
    with pytest.raises(service.DocumentError) as exc:
        service.extract_document(b"%PDF-too big")
    assert exc.value.status_code == 413


@pytest.mark.parametrize(
    "outcome, status",
    [
        (subprocess.TimeoutExpired("worker", 120), 504),
        (OSError("private path"), 503),
        (SimpleNamespace(returncode=2, stdout=b"private details"), 503),
        (SimpleNamespace(returncode=1, stdout=b"private document"), 422),
        (SimpleNamespace(returncode=0, stdout=b"invalid JSON"), 502),
    ],
)
def test_worker_failures_are_safe_public_errors(monkeypatch, outcome, status):
    """Map worker failures to API errors without exposing private diagnostics."""
    run = (
        Mock(side_effect=outcome)
        if isinstance(outcome, Exception)
        else Mock(return_value=outcome)
    )
    monkeypatch.setattr(service.subprocess, "run", run)
    with pytest.raises(service.DocumentError) as exc:
        service.extract_document(b"%PDF-input")
    assert exc.value.status_code == status
    assert "private" not in str(exc.value)


def test_worker_uses_fixed_command_stdin_and_timeout(monkeypatch):
    """Pass untrusted bytes through stdin to a fixed command with a deadline."""
    document = ExtractedDocument(text="Synthetic text.", pages=1)
    run = Mock(
        return_value=SimpleNamespace(returncode=0, stdout=document.model_dump_json())
    )
    monkeypatch.setattr(service.subprocess, "run", run)
    assert service.extract_document(b"%PDF-input") == document
    assert run.call_args.args[0][-1] == "documentation_assistant.backend.ocr.worker"
    assert run.call_args.kwargs["input"] == b"%PDF-input"
    assert run.call_args.kwargs["timeout"] == 120
    assert "shell" not in run.call_args.kwargs


def image_bytes():
    """Return a small real image while faking only the recognition engine."""
    output = BytesIO()
    Image.new("RGB", (20, 20), "white").save(output, format="PNG")
    return output.getvalue()


def test_worker_image_recognition_and_dimension_limit(monkeypatch):
    """Decode a real image and reject oversized dimensions before recognition."""
    recognize = Mock(return_value="Extracted notes.")
    monkeypatch.setattr(worker, "_recognize", recognize)
    assert worker.extract_pages(image_bytes()).text == "Extracted notes."
    recognize.reset_mock()
    monkeypatch.setattr(worker, "MAX_IMAGE_PIXELS", 100)
    with pytest.raises(ValueError, match="dimensions"):
        worker.extract_pages(image_bytes())
    recognize.assert_not_called()


def test_blank_image_does_not_produce_a_successful_import(monkeypatch):
    """Treat an empty recognition result as an error rather than usable notes."""
    monkeypatch.setattr(worker, "_recognize", Mock(return_value=""))
    with pytest.raises(ValueError, match="No readable text"):
        worker.extract_pages(image_bytes())
