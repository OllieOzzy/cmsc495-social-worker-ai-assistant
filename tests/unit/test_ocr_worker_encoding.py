"""Keep the worker's JSON protocol independent of the operating-system locale."""

from io import BytesIO, TextIOWrapper
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from documentation_assistant.backend.ocr import worker
from documentation_assistant.backend.schemas.documents import ExtractedDocument


@pytest.mark.parametrize("encoding", ["cp1252", "ascii"])
@pytest.mark.parametrize("text", ["José", "你好 — café"])
def test_worker_output_is_utf8_under_non_utf8_pipe_encodings(
    monkeypatch, encoding, text
):
    """A successful transcription survives the same JSON decoding used by the parent."""
    output = BytesIO()
    pipe = TextIOWrapper(output, encoding=encoding)
    monkeypatch.setattr(
        worker.sys, "stdin", SimpleNamespace(buffer=BytesIO(b"document"))
    )
    monkeypatch.setattr(worker.sys, "stdout", pipe)
    monkeypatch.setattr(
        worker,
        "extract_pages",
        Mock(return_value=ExtractedDocument(text=text, pages=1)),
    )

    assert worker.main() == 0
    pipe.flush()
    assert ExtractedDocument.model_validate_json(output.getvalue()).text == text
