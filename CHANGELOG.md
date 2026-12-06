# Changelog

Major changes to the DAP Documentation Assistant.

## 1.2.1

### Fixed

- Pinned ONNX Runtime to 1.23.2 on every platform to provide a Python 3.12
  package for Intel Macs running macOS 13 or newer. The original 1.2.0 wheel
  retains its 1.32.0 requirement; install the 1.2.1 wheel to receive the fix.
- Added Intel macOS installed-wheel validation alongside Windows, Ubuntu,
  and Apple Silicon macOS, including real PNG/PDF recognition.

### Changed

- Installed-wheel validation follows every successful wheel build, including
  builds on non-main branch pushes. The final versioned artifact upload stays
  limited to pushes to `main` (including PR merges) and manual runs on `main`.
- Live Ollama smoke tests also run on Intel macOS. The optional Ubuntu DAP
  quality and timing job waits for all four environment smoke jobs to pass.
- The quality job exposes named setup, evaluation, summary, artifact-upload,
  and diagnostic steps. Smoke and quality execution share the same Ollama
  scripts; the ten cases, generation settings, assertions, and timing scope
  are unchanged.

### Upgrade Notes

- Stop the app, back up its database, and install
  `dap_app-1.2.1-py3-none-any.whl` with the existing environment's Python.
  The dependency update installs ONNX Runtime 1.23.2 automatically.
- Retain the same working folder or `DAP_DB_PATH`. This patch does not change
  the report database schema or the manual, AI-assisted, and document-import
  workflows. The existing 1.2.0 demo still illustrates the application workflow.

## 1.2.0

This release adds local document import while retaining the existing workflow
without login or user accounts.

### Added

- Live Ollama quality evaluation now covers ten synthetic cases, including
  negation, tentative referrals, and instructions embedded in notes. The optional
  CI job records request timings and uploads drafts, environment/model details,
  test outcomes, and a human-review checklist. Timing is informational;
  automated quality checks do not establish overall AI accuracy.
- PNG, JPEG, and PDF text extraction through a dedicated backend OCR worker,
  using RapidOCR and bundled models without Ollama or a separate OCR executable.
- A frontend upload panel with file browsing and drag-and-drop, editable text
  review, and explicit Append/Replace insertion into Session Notes. Unsaved
  notes and Session Details are preserved; extraction does not save a report.
- Limits for uploaded bytes, PDF pages, decoded dimensions, extracted output,
  and worker runtime. The worker process is terminated on timeout, and the
  existing 4,000-character notes limit is checked without silent truncation.
- OCR unit and integration tests covering validation, worker failures, PDF
  handling, reviewed insertion, and saving imports into existing drafts.
- Real PNG/PDF recognition in the installed-wheel checker used by the Windows,
  Ubuntu, and macOS validation jobs.
- Document import setup, workflow, data-handling, and recognition-limit guides.

### Changed

- Clarified the DAP prompt's handling of scoped denials, instructions embedded
  in notes, and proposed next steps that remain undecided. Assessment wording
  emphasizes documented progress and professional observations in school sessions.
  Additional guidance limits unsupported motivation judgments, reduces repeated
  future actions in Data, and preserves each planned action's timing and certainty.
- Bandit scans frontend and backend code. Coverage combines both test suites
  and requires at least 90% independently for frontend and backend.
- Branch pushes build a candidate wheel after checks pass. Cross-platform
  validation runs on PRs targeting `main`, pushes to `main`, and manual runs on
  `main`; final versioned uploads remain limited to main pushes and manual main runs.
- Git attributes and EditorConfig keep repository text line endings consistent
  across platforms while preserving PDF files as binary.

### Fixed

- Worker JSON is explicitly encoded as UTF-8, preserving non-ASCII recognized
  text regardless of the Windows pipe encoding.
- Transparent PNGs are composited onto white before recognition, preserving
  visible ink in RGBA, grayscale-alpha, and palette images.

### Upgrade Notes

- Stop the app and back up its database before installing
  `dap_app-1.2.0-py3-none-any.whl` with the existing environment's Python.
  Retain the same working folder or `DAP_DB_PATH` to keep saved reports.
- OCR requires the additional Python dependencies installed with the wheel.
  Package installation needs access to downloads; recognition uses local models.
- This update does not introduce accounts or alter the report database for OCR.
  Uploaded documents and previews are not saved in SQLite; only notes explicitly
  saved through the report workflow are persisted.
- Review all extracted text against its source. Handwriting quality varies;
  representative handwritten samples still need acceptance testing.

## 1.1.0

This release focuses on reliability, regression testing, and reducing repeated
work before adding features such as OCR or containerization.

### Added

- Frontend unit tests for API handling, forms, sidebar navigation, routing,
  report actions, and PDF download controls.
- Frontend integration tests for saving and reopening reports, approval and
  reopening, deletion, unsaved changes, stale saves, and backend reconnection.
- Backend regression tests for session-time validation, partial updates,
  missing reports, and edits or deletion during AI regeneration.
- Tests for HTTP client reuse, browser-session isolation, cleanup, and local
  access when environment proxies are configured.

### Changed

- Report history displays 25 reports per page with Previous and Next controls.
  Applying or clearing filters returns to the first page.
- `GET /reports` now returns up to 25 summaries by default. API clients can
  request pages with `limit` (1–100) and `offset` (zero or greater). The response
  remains a JSON array; filters apply before pagination.
- Service-status results are reused for 60 seconds across full-page reruns.
  Startup checks, automatic refreshes, and immediate manual retries remain.
- SQLite table creation and missing-column upgrades run during backend startup
  instead of on every storage operation.
- Generation and regeneration share an async Ollama HTTP client until backend
  shutdown. The 240-second timeout and proxy bypass remain unchanged.
- Frontend HTTP clients are reused within each browser session and proxy policy,
  then closed when Streamlit releases their cached resources.
- Wheel building and cross-platform validation run on PRs targeting `main`,
  pushes to `main`, and manual runs on `main`. Other branch runs retain the
  regular checks and tests. The final versioned artifact upload remains limited
  to pushes and manual runs on `main`.
- Setup, testing, release, and troubleshooting guides reflect the packaged app
  and the updated frontend and backend behavior.

### Fixed

- The generation prompt explicitly places a student's documented response to an
  intervention in Assessment, with regression checks for improvement, no reported
  improvement, and an intervention without a recorded response.
- Malformed JSON and missing or unusable API error details no longer break
  frontend error reporting; a fallback message is shown.
- HTTP `422` responses display actionable session-time and field-validation
  explanations without showing submitted input or internal error context.
- Local backend requests bypass environment proxies for localhost and literal
  loopback IPs. Remote backends retain environment proxy and certificate settings.
- Windows installed-wheel checks clean up the launcher process tree before
  removing temporary files and stream launcher output into CI logs.

### Upgrade Notes

- Stop the app and back up its database before upgrading. Install
  `dap_app-1.1.0-py3-none-any.whl` using the existing environment's Python, then
  launch from the same working folder or retain the same `DAP_DB_PATH`.
- Existing reports remain in SQLite. Startup adds missing columns when needed.
- API consumers that previously expected all reports from one request must
  follow pagination to retrieve the complete history.
- Python 3.12 remains the documented and CI-tested setup. Ollama and its model
  are separate installations; handwritten drafts do not require them.

## 1.0.0

Initial packaged release with:

- Manual and local AI-assisted DAP drafting with source-note review.
- SQLite report storage, search filters, and revision conflict checks.
- Editing, regeneration, approval, reopening, and draft deletion workflows.
- Template-based PDF exports with continuation pages and draft or approval markings.
- The `dap-assistant` launcher for FastAPI and Streamlit.
- A Python wheel, cross-platform installed-app CI checks, and live Ollama tests.
