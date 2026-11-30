"""Accept bounded document bodies and return text for human review."""

from fastapi import APIRouter, HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool

from documentation_assistant.backend.auth.dependencies import (
    BearerCredentials,
    CurrentUser,
    get_current_user,
)
from documentation_assistant.backend.ocr.service import DocumentError, extract_document
from documentation_assistant.backend.schemas.documents import (
    MAX_UPLOAD_BYTES,
    ExtractedDocument,
)

router = APIRouter(prefix="/documents", tags=["Document import"])


@router.post(
    "/extract-text",
    response_model=ExtractedDocument,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                kind: {"schema": {"type": "string", "format": "binary"}}
                for kind in ("image/png", "image/jpeg", "application/pdf")
            },
        }
    },
)
async def extract_text(
    request: Request,
    response: Response,
    user: CurrentUser,
    credentials: BearerCredentials,
) -> ExtractedDocument:
    """Stream a raw image/PDF body; file names and MIME declarations are not trusted.

    The frontend sends uploaded bytes directly, avoiding multipart buffering
    before validation. Stop reading at the upload limit, including chunked bodies.
    Require a live account before processing and recheck the initiating session
    before returning its private preview. Extraction does not write a report.
    """
    headers = {"Cache-Control": "no-store"}
    response.headers.update(headers)
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                413, "Documents must be 10 MiB or smaller.", headers=headers
            )
        data.extend(chunk)
    lock = request.app.state.ocr_lock
    if not lock.acquire(blocking=False):
        raise HTTPException(
            429,
            "Document extraction is busy. Please try again shortly.",
            headers={**headers, "Retry-After": "3"},
        )
    try:
        result = await run_in_threadpool(extract_document, bytes(data))
        await run_in_threadpool(get_current_user, request, credentials)
        return result
    except DocumentError as exc:
        raise HTTPException(exc.status_code, str(exc), headers=headers) from exc
    finally:
        lock.release()
