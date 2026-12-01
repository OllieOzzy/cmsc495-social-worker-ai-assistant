"""Upload, review, and explicitly insert extracted text without saving a report."""

from hashlib import sha256

import streamlit as st

from .api_client import request_api

MAX_NOTES_CHARACTERS = 4000
_MAX_UPLOAD_BYTES = 10 * 1024 * 1024
_EXTRACTION_TIMEOUT = 135


def combine_notes(existing: str, reviewed: str, mode: str) -> str:
    """Preserve existing notes on append and reject empty or oversized imports."""
    reviewed = reviewed.strip()
    if not reviewed:
        raise ValueError("Review and enter the text you want to insert.")
    if mode not in {"Append", "Replace"}:
        raise ValueError("Choose Append or Replace.")
    combined = (
        f"{existing.rstrip()}\n\n{reviewed}"
        if mode == "Append" and existing.strip()
        else reviewed
    )
    if len(combined) > MAX_NOTES_CHARACTERS:
        raise ValueError(
            "Session Notes cannot exceed 4,000 characters. Shorten the reviewed "
            "text or your existing notes before inserting. Nothing was changed."
        )
    return combined


def clear_document_import() -> None:
    """Discard document previews when starting or opening a different report."""
    for key in list(st.session_state):
        if key.startswith("document_import_"):
            del st.session_state[key]


def apply_pending_import(form_key: str, notes_key: str) -> None:
    """Apply an accepted import before Streamlit instantiates the notes widget."""
    pending = f"document_import_{form_key}_pending"
    if pending in st.session_state:
        st.session_state[notes_key] = st.session_state.pop(pending)


def render_document_import(form_key: str) -> str | None:
    """Render inside the notes form so import actions submit unsaved fields too.

    Keeping the uploader and buttons in this form preserves pending session
    details and notes when opening, extracting, closing, or inserting text.
    """
    prefix = f"document_import_{form_key}"
    if not st.session_state.get(f"{prefix}_open"):
        if st.form_submit_button("Import document", icon=":material/upload_file:"):
            return "open"
        return None
    with st.expander("Import document", expanded=True):
        st.caption(
            "Browse or drag and drop a PNG, JPEG, or PDF. Up to 10 MiB and 5 pages."
        )
        st.file_uploader(
            "Choose a document",
            type=["png", "jpg", "jpeg", "pdf"],
            max_upload_size=10,
            key=f"{prefix}_upload",
        )
        extract = st.form_submit_button(
            "Extract text", icon=":material/document_scanner:"
        )
        result = st.session_state.get(f"{prefix}_result")
        action = "extract" if extract else None
        if result is not None and not extract:
            st.warning(
                "Review the extracted text carefully, especially handwriting, names, "
                "dates, numbers, and words such as 'not'. OCR may miss or misread text."
            )
            for warning in result["warnings"]:
                st.warning(warning)
            revision = st.session_state.get(f"{prefix}_revision", 0)
            st.text_area(
                "Review extracted text",
                value=result["text"],
                height=280,
                max_chars=20_000,
                key=f"{prefix}_review_{revision}",
            )
            st.caption(
                "Session Notes has a 4,000-character limit, including existing notes when appending."
            )
            st.radio(
                "Insert mode",
                ["Append", "Replace"],
                horizontal=True,
                key=f"{prefix}_mode",
                help="Append adds text below existing notes. Replace overwrites them.",
            )
            if st.form_submit_button(
                "Insert into Session Notes", icon=":material/note_add:"
            ):
                action = "insert"
        if st.form_submit_button("Close import"):
            action = "close"
    return action


def handle_document_import(action: str | None, form_key: str, notes: str) -> bool:
    """Handle an explicit import action before any report creation or update."""
    if action is None:
        return False
    prefix = f"document_import_{form_key}"
    if action in {"open", "close"}:
        st.session_state[f"{prefix}_open"] = action == "open"
        st.session_state.pop(f"{prefix}_result", None)
        st.rerun()
    upload = st.session_state.get(f"{prefix}_upload")
    if upload is None:
        st.error("Choose a document first.")
        return True
    if upload.size > _MAX_UPLOAD_BYTES:
        st.error("Documents must be 10 MiB or smaller.")
        return True
    data = upload.getvalue()
    fingerprint = sha256(data).hexdigest()
    if action == "extract":
        st.session_state.pop(f"{prefix}_result", None)
        with st.spinner("Extracting document text…"):
            result = request_api(
                "POST",
                "/documents/extract-text",
                content=data,
                timeout=_EXTRACTION_TIMEOUT,
            )
        if result is not None:
            st.session_state[f"{prefix}_result"] = result
            st.session_state[f"{prefix}_fingerprint"] = fingerprint
            st.session_state[f"{prefix}_revision"] = (
                st.session_state.get(f"{prefix}_revision", 0) + 1
            )
            st.rerun()
        return True
    if fingerprint != st.session_state.get(f"{prefix}_fingerprint"):
        st.error(
            "The selected document changed. Extract its text again before inserting."
        )
        return True
    revision = st.session_state.get(f"{prefix}_revision", 0)
    try:
        combined = combine_notes(
            notes,
            st.session_state.get(f"{prefix}_review_{revision}", ""),
            st.session_state.get(f"{prefix}_mode", "Append"),
        )
    except ValueError as exc:
        st.error(str(exc))
        return True
    # A second render updates the keyed notes widget before it is instantiated.
    st.session_state[f"{prefix}_pending"] = combined
    st.session_state[f"{prefix}_open"] = False
    st.session_state.pop(f"{prefix}_result", None)
    st.session_state["report_notice"] = (
        "Reviewed document text inserted into Session Notes."
    )
    st.rerun()
    return True
