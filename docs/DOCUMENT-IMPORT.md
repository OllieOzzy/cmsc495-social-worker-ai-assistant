# Import Documents into Session Notes

## Setup

Document import is included in 1.2.1. Installing the 1.2.1 wheel also installs
its OCR dependencies. For a source checkout, run this from the repository root
with your Python 3.12 environment active:

```shell
python -m pip install -r requirements.txt
```

Start FastAPI and Streamlit using the existing backend and frontend guides.
RapidOCR, ONNX Runtime, Pillow, and PDFium are installed with the Python
dependencies. The pinned RapidOCR package includes its recognition models.
Extraction runs locally without Ollama, an LLM, a Tesseract executable, or a
cloud OCR service. Installing packages still requires access to their downloads.

Version 1.2.1 pins ONNX Runtime to 1.23.2 on every platform. Its Python 3.12
Intel Mac package requires macOS 13 or newer. The original 1.2.0 release wheel
pins ONNX Runtime 1.32.0, which has no Intel macOS package. Intel Mac users
should install the 1.2.1 wheel or use this source checkout. Installing the older
runtime alone does not change the original 1.2.0 wheel's dependency requirement.

## Upload and Review

1. On the Session Notes screen, click **Import document**.
2. Browse for a file or drag it into **Choose a document**.
3. Click **Extract text**. Extraction may take a few seconds; the first request
   starts a worker and loads its local models.
4. Read and correct **Review extracted text**. Check handwriting, missing lines,
   names, negation, numbers, dates, and page order against the source document.
5. Choose **Append** to add the text below existing notes or **Replace** to
   overwrite them. With empty notes, either option inserts the reviewed text.
6. Click **Insert into Session Notes**. Continue editing the notes as needed.
7. Choose **Written by hand** or **AI-assisted draft** using the normal workflow.

Extraction and insertion do not save a report or generate DAP sections. Session
Details and existing notes are preserved while opening, extracting, or closing
the panel. Each action submits the enclosing form so pending edits are retained.
After insertion, the preview closes to avoid accidentally inserting it twice.
Changing the selected file requires extracting it again before insertion.

## Limits and Recognition Quality

| Limit | Behavior |
| --- | --- |
| Formats | Single-frame PNG or JPEG images and unencrypted PDFs. File contents are checked, not just extensions. |
| Upload size | Up to 10 MiB. The backend also bounds streamed uploads. |
| PDF length | Up to 5 pages, recognized in page order. |
| Decoded page size | At most 20 million pixels and 10,000 pixels on either axis. PDFs are rendered at twice their point dimensions. |
| Extraction time | A 120-second worker deadline; a timed-out child is killed and reaped. |
| Extracted preview | Up to 20,000 characters. Larger results fail instead of being silently truncated. |
| Session Notes | Up to 4,000 characters, including existing notes when appending. Shorten the text before inserting if necessary. |
| Concurrent extraction | One document at a time per backend process. A busy response can be retried. |

PDF pages are rendered and recognized even if they already contain embedded
text, so handwritten additions are not skipped simply because printed text is
present. This does not guarantee every annotation will be recognized.

Printed synthetic samples have been verified locally. Handwriting accuracy has
not yet been established using representative samples from multiple writers.
Unclear writing, crossings-out, columns, and image quality can cause omissions
or incorrect transcription. Human review is required. An empty page within a
PDF produces a warning; a document with no detected text returns an error.

## Architecture and Data Handling

```mermaid
flowchart TD
    UI["Streamlit upload and review"] --> API["POST /documents/extract-text"]
    API --> Worker["Bounded local worker process"]
    Worker --> Raster["Pillow / PDFium"]
    Raster --> OCR["RapidOCR · local bundled models"]
    OCR --> Preview["Editable extracted text"]
    Preview --> Notes["Explicit insertion into Session Notes"]
    classDef frontend fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef backend fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef recognition fill:#CCFBF1,stroke:#0F766E,color:#134E4A
    class UI,Preview,Notes frontend
    class API,Worker backend
    class Raster,OCR recognition
```

Uploads travel in the request body, then to the worker over stdin. Filenames
are never used as server paths. The app does not save uploaded files or
extraction previews in SQLite. The browser session retains the upload and
preview while editing; starting/opening another report clears import state.
Only the explicitly saved report's source notes are persisted.

The worker is a separate process with time and input limits, not an OS security
sandbox. This version does not require login. Keep the unauthenticated backend
on a trusted local machine and use synthetic data for development and testing.

## Testing and Packaging

```shell
python -m pytest tests/unit/test_document_ocr.py tests/unit/test_frontend_document_import.py tests/integration/test_document_import_api.py tests/integration/test_frontend_document_import.py -v
```

Regular tests mock recognition while exercising validation, PDF rendering,
worker-error mapping, busy recovery, review edits, Append/Replace, pending
Session Details, oversized notes, and the real manual-save workflow. Streamlit
AppTest substitutes the browser file chooser boundary; manually check browsing
and drag-and-drop in the browser too.

The installed-wheel checker runs real PNG and PDF recognition using generated
synthetic inputs, then verifies the existing report/PDF workflow. Every successful
CI wheel build triggers Windows, Ubuntu, Apple Silicon macOS, and Intel macOS
validation jobs using this checker. Hosted results are needed to confirm the
pinned OCR dependencies on each runner. No separate OCR CI workflow or model
download step is required.

Manually test synthetic handwritten notes from multiple writers before relying
on handwriting recognition. Compare the extracted text against each original,
especially omissions, crossed-out words, negation, dates, and numbers.
