"""Run untrusted document parsing in a time-bounded child process."""

import os

# Run only the fixed local Python worker below, never a shell or uploaded command.
import subprocess  # nosec B404
import sys
from pathlib import Path

from pydantic import ValidationError

from documentation_assistant.backend.schemas.documents import (
    EXTRACTION_TIMEOUT_SECONDS,
    MAX_UPLOAD_BYTES,
    ExtractedDocument,
)


class DocumentError(ValueError):
    """Carry a safe public message and HTTP status without document contents."""

    def __init__(self, message: str, status_code: int = 422):
        """Attach a public error message and its HTTP response status."""
        super().__init__(message)
        self.status_code = status_code


def validate_upload(data: bytes) -> None:
    """Reject unsupported signatures before importing any image or PDF parser."""
    if not data:
        raise DocumentError("Choose a nonempty PNG, JPEG, or PDF document.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise DocumentError("Documents must be 10 MiB or smaller.", 413)
    if not data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"%PDF-")):
        raise DocumentError("Only PNG, JPEG, and PDF documents are supported.", 415)


def extract_document(data: bytes) -> ExtractedDocument:
    """Extract without storing uploads or blocking the server's event loop.

    The API calls this synchronous function in its thread pool. A separate
    process bounds native parser/inference time and releases model memory on
    completion. This is process isolation, not an OS security sandbox. No user
    filename becomes a filesystem path, and inputs travel only over stdin.
    """
    validate_upload(data)
    environment = os.environ.copy()
    # Source checkouts and installed wheels both resolve the same package root.
    root = str(Path(__file__).resolve().parents[3])
    environment["PYTHONPATH"] = os.pathsep.join(
        part for part in (root, environment.get("PYTHONPATH", "")) if part
    )
    try:
        # Arguments are fixed; untrusted document bytes go only to stdin.
        result = subprocess.run(  # nosec B603
            [sys.executable, "-m", "documentation_assistant.backend.ocr.worker"],
            input=data,
            capture_output=True,
            timeout=EXTRACTION_TIMEOUT_SECONDS,
            check=False,
            env=environment,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired as exc:
        # subprocess.run kills and waits for its child before raising.
        raise DocumentError(
            "Text extraction timed out. Try a smaller document.", 504
        ) from exc
    except OSError as exc:
        raise DocumentError("The text extraction worker could not start.", 503) from exc
    if result.returncode == 2:
        raise DocumentError(
            "OCR is unavailable. Reinstall the app's OCR dependencies.", 503
        )
    if result.returncode:
        raise DocumentError(
            "Could not extract text. Check the document is readable, unencrypted, "
            "no more than 5 pages, and no more than 20 million pixels per page."
        )
    try:
        return ExtractedDocument.model_validate_json(result.stdout)
    except ValidationError as exc:
        raise DocumentError(
            "The text extraction worker returned an invalid result.", 502
        ) from exc
