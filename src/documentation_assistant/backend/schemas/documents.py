"""Bound document extraction results independently of reports and accounts."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_DOCUMENT_PAGES = 5
MAX_IMAGE_PIXELS = 20_000_000
MAX_EXTRACTED_CHARACTERS = 20_000
EXTRACTION_TIMEOUT_SECONDS = 120


class ExtractedDocument(BaseModel):
    """Return text for human correction without creating or modifying a report."""

    model_config = ConfigDict(extra="forbid")

    text: Annotated[str, Field(min_length=1, max_length=MAX_EXTRACTED_CHARACTERS)]
    pages: Annotated[int, Field(ge=1, le=MAX_DOCUMENT_PAGES)]
    warnings: list[str] = Field(default_factory=list, max_length=MAX_DOCUMENT_PAGES)
