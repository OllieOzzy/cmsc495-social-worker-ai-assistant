# DAP Documentation Assistant

AI-powered documentation assistant for school social workers, developed as a UMGC CMSC 495 capstone project.

### Group 6

- **Oliver Sung** — Lead Architect
- **Robert Williams** — Interface Designer
- **Mikia Robinson** — Integration Lead

See [Team Contributions](CONTRIBUTIONS.md) for each member's responsibilities
and shared testing work.

## Quick Start

[Watch the 1.2.0 demo](https://github.com/OllieOzzy/cmsc495-social-worker-ai-assistant/releases/download/1.2.0/demo120.mp4)

The recorded workflow also applies to 1.2.1.

Install Python 3.12, then download `dap_app-1.2.1-py3-none-any.whl` from the
**Assets** section of the [GitHub release](https://github.com/OllieOzzy/cmsc495-social-worker-ai-assistant/releases).
Save the wheel in a folder you want to use for the app and open a terminal in that folder.
Installation downloads the required Python dependencies. The `dap-assistant`
launcher starts the backend and frontend together.

### Windows PowerShell

If you need Python 3.12, install the Python Install Manager, open a new
PowerShell window, and run `py install 3.12`. [Python Install Manager guide](https://docs.python.org/3/using/windows.html#python-install-manager)

Once `py -3.12 --version` shows Python 3.12, run the commands below. If
`python --version` already shows Python 3.12, you can use
`python -m venv .venv` for the first command instead.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\dap_app-1.2.1-py3-none-any.whl
.\.venv\Scripts\dap-assistant.exe
```

### macOS and Linux

The pinned OCR runtime's Python 3.12 package requires macOS 13 or newer on Intel
Macs. Version 1.2.1 fixes the original 1.2.0 wheel's ONNX Runtime dependency pin;
see [document import setup](docs/DOCUMENT-IMPORT.md#setup).

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install ./dap_app-1.2.1-py3-none-any.whl
./.venv/bin/dap-assistant
```

Open `http://127.0.0.1:8501` in your browser. Choose **Written by hand** to get
started. For **AI-assisted draft**, start Ollama and install the default model
with `ollama pull qwen3:8b`. Follow the [local Ollama setup guide](docs/LOCAL-OLLAMA-SETUP.md)
for platform-specific instructions.

The app saves reports in `data/dap.db` under the folder where you launched it.
Press **Ctrl+C** in the launch terminal to stop the app.

### Upgrade an existing installation

Stop the app before upgrading. Keep a backup of `data/dap.db` while the app
is stopped, or back up the file selected by `DAP_DB_PATH` if you configured
another location. Install the new wheel using the same environment's Python
and the installation command above, then launch the app from the same working
folder so it finds the existing database. Startup adds any missing schema
columns without deleting saved reports.

The wheel installs the frontend, backend, PDF template, generation prompt,
and dependencies for local document recognition. No separate OCR executable
or model setup is required for the pinned OCR packages.
Ollama and its model are installed separately and are only needed for AI-assisted
drafting. See the [Ollama guide](docs/LOCAL-OLLAMA-SETUP.md) to choose another model.

## Document Import

**Import document** accepts PNG, JPEG, and PDF files.
Extract text locally, correct the preview, then explicitly append it to or replace
Session Notes. Ollama is not required for extraction or manual drafting.
See the [document import guide](docs/DOCUMENT-IMPORT.md) for setup, limits, and
handwriting limitations. This version does not require login or user accounts.

## 🗂️ Repository Structure

```text
📁 cmsc495-social-worker-ai-assistant/
├── 📄 README.md
├── 📄 CHANGELOG.md
├── 📄 CONTRIBUTIONS.md
├── ⚙️ pyproject.toml
├── 📄 requirements.txt
├── ⚙️ .editorconfig
├── ⚙️ .gitattributes
├── ⚙️ .gitignore
├── 📁 .github/
│   ├── 📁 actions/
│   │   └── 📁 setup-live-ollama/
│   │       ├── ⚙️ action.yml
│   │       ├── 📜 install-ollama.ps1
│   │       └── 📜 run-tests.ps1
│   └── 📁 workflows/
│       ├── ⚙️ ci.yml
│       └── ⚙️ live-ollama.yml
├── 📁 docs/
│   ├── 📄 LOCAL-OLLAMA-SETUP.md
│   ├── 📄 DOCUMENT-IMPORT.md
│   ├── 📄 AI-EVALUATION.md
│   ├── 📁 evaluation/          # Archived live CI results and summaries
│   ├── 📁 live_test_cases/     # Five exploratory cases, source notes, and screenshots
│   └── 📁 templates/
│       └── 📋 School_Social_Work_DAP_Session_Note.pdf
├── 📁 scripts/
│   └── 🐍 preview_pdf.py
├── 📁 src/
│   └── 📁 documentation_assistant/
│       ├── 🐍 __init__.py
│       ├── 🐍 launcher.py
│       ├── 📁 backend/
│       │   ├── 📄 README.md
│       │   ├── 🐍 __init__.py
│       │   ├── 🐍 main.py
│       │   ├── 📁 api/
│       │   │   ├── 🐍 __init__.py
│       │   │   ├── 🐍 health.py
│       │   │   ├── 🐍 documents.py
│       │   │   └── 🐍 reports.py
│       │   ├── 📁 db/
│       │   │   ├── 🐍 __init__.py
│       │   │   ├── 🐍 connection.py
│       │   │   └── 🐍 drafts.py
│       │   ├── 📁 export/
│       │   │   ├── 🐍 __init__.py
│       │   │   ├── 🐍 pdf.py
│       │   │   └── 📁 templates/
│       │   │       └── 📋 School_Social_Work_DAP_Session_Note.pdf
│       │   ├── 📁 llm/
│       │   │   ├── 🐍 __init__.py
│       │   │   ├── 🐍 ollama.py
│       │   │   └── 📁 prompts/
│       │   │       ├── 📄 README.md
│       │   │       └── 📝 dap_generation.txt
│       │   ├── 📁 ocr/
│       │   │   ├── 🐍 __init__.py
│       │   │   ├── 🐍 service.py
│       │   │   └── 🐍 worker.py
│       │   └── 📁 schemas/
│       │       ├── 🐍 __init__.py
│       │       ├── 🐍 documents.py
│       │       └── 🐍 reports.py
│       └── 📁 frontend/
│           ├── 📄 README.md
│           ├── 🐍 __init__.py
│           ├── 🐍 api_client.py
│           ├── 🐍 app.py
│           ├── 🐍 document_import.py
│           ├── 🐍 forms.py
│           ├── 🐍 reports.py
│           └── 🐍 sidebar.py
└── 📁 tests/
    ├── 📁 integration/
    │   ├── 🧪 test_frontend_recovery.py
    │   ├── 🧪 test_frontend_reports.py
    │   ├── 🧪 test_document_import_api.py
    │   ├── 🧪 test_frontend_document_import.py
    │   ├── 🧪 test_health_api.py
    │   ├── 🧪 test_report_pdf.py
    │   └── 🧪 test_reports_api.py
    ├── 📁 llm/
    │   ├── 🐍 conftest.py
    │   ├── 🧪 test_dap_quality.py
    │   └── 🧪 test_live_ollama.py
    ├── 📁 packaging/
    │   └── 🐍 check_installed_wheel.py
    └── 📁 unit/
        ├── 🧪 test_db_connection.py
        ├── 🧪 test_drafts.py
        ├── 🧪 test_document_ocr.py
        ├── 🧪 test_frontend_api_client.py
        ├── 🧪 test_frontend_app.py
        ├── 🧪 test_frontend_forms.py
        ├── 🧪 test_frontend_document_import.py
        ├── 🧪 test_frontend_reports.py
        ├── 🧪 test_frontend_sidebar.py
        ├── 🧪 test_health_handler.py
        ├── 🧪 test_llm_evaluation.py
        ├── 🧪 test_ocr_image_transparency.py
        ├── 🧪 test_ocr_worker_encoding.py
        ├── 🧪 test_ollama.py
        ├── 🧪 test_pdf_renderer.py
        ├── 🧪 test_report_handlers.py
        └── 🧪 test_report_schemas.py
```

The backend creates or upgrades the local SQLite database during startup.
Its default path is `data/dap.db` relative to the folder where the backend or
launcher runs. Set `DAP_DB_PATH` to choose another file. Git ignores the
repository's `data/` folder.

## Architecture

```mermaid
flowchart TD
    Worker["School social worker"]
    UI["Streamlit frontend"]
    API["FastAPI backend"]
    AI["Local Ollama"]
    DB[("Local SQLite")]
    PDF["PDF exporter"]
    OCR["Local OCR worker<br/>RapidOCR · image and PDF recognition"]

    Worker -->|"Enter notes or start a manual draft"| UI
    UI -->|"Show source notes and DAP for review"| Worker
    UI <-->|"Report requests, responses, and PDFs"| API
    API <-->|"Generate DAP from source notes"| AI
    API <-->|"Store and retrieve notes and reports"| DB
    API <-->|"Export a saved draft or approved report"| PDF
    API <-->|"Extract uploaded text for review"| OCR

    classDef user fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef frontend fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef backend fill:#FDF4FF,stroke:#E879F9,color:#000000,stroke-width:2px
    classDef ai fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef storage fill:#DCFCE7,stroke:#15803D,color:#14532D,stroke-width:2px
    classDef export fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px

    class Worker user
    class UI frontend
    class API backend
    class AI,OCR ai
    class DB storage
    class PDF export
```

See the [frontend guide](src/documentation_assistant/frontend/README.md) and
[backend guide](src/documentation_assistant/backend/README.md) for setup and
detailed diagrams.

## Continuous Integration

```mermaid
flowchart TD
    Start["Push, pull request, or manual run"]
    Start --> Checks["Workflow and Python linting, formatting, and security checks"]
    Start --> Unit["Unit tests"]
    Start --> Integration["Integration tests"]

    Unit --> Coverage["Backend and frontend coverage<br/>90% minimum each"]
    Integration --> Coverage
    Checks --> Eligible{"Branch push, PR to main,<br/>or manual run on main?"}
    Coverage --> Eligible
    Eligible -->|"Yes, after all checks pass"| Build["Build one wheel"]
    Eligible -->|"Other CI runs"| Skip["Skip wheel jobs"]

    Build --> Candidate["Upload candidate wheel"]
    Candidate --> Windows["Validate on Windows"]
    Candidate --> Linux["Validate on Ubuntu"]
    Candidate --> Mac["Validate on macOS<br/>Apple Silicon and Intel"]

    Windows --> Validated["All wheel validations pass"]
    Linux --> Validated
    Mac --> Validated
    Validated --> ReleaseEligible{"Push or manual run<br/>on main?"}
    ReleaseEligible -->|"Yes"| Upload["Upload dap-app-1.2.1.zip"]
    ReleaseEligible -->|"Other branch or pull request"| Ready["Candidate wheel validation complete"]

    classDef trigger fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef checks fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef build fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95,stroke-width:2px
    classDef validation fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef decision fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px
    classDef artifact fill:#DCFCE7,stroke:#15803D,color:#14532D,stroke-width:2px

    class Start,Skip,Ready trigger
    class Checks,Unit,Integration,Coverage checks
    class Build build
    class Windows,Linux,Mac,Validated validation
    class Eligible,ReleaseEligible decision
    class Upload,Candidate artifact
```

The [CI Pipeline](.github/workflows/ci.yml) runs on pushes, pull requests, and
manual runs. It uses Ubuntu 24.04 and Python 3.12 for the Python checks.

| Job | What it checks |
| --- | --- |
| Workflow Linting | actionlint checks GitHub Actions workflow syntax and expressions. |
| Workflow Formatting | Prettier checks YAML formatting under `.github/`. |
| Workflow Security | zizmor reports security findings. Scanner errors fail the job. |
| Python Linting | Ruff checks for issues such as unused imports. |
| Python Formatting | Ruff checks Python formatting. |
| Python Security | Bandit scans backend and frontend Python code. |
| Dependency Security | pip-audit checks the dependencies in `requirements.txt` for known vulnerabilities. |
| Unit Tests | Pytest checks backend validation, Ollama response parsing, and frontend API handling, forms, routing, and actions. |
| Integration Tests | Pytest checks FastAPI and SQLite workflows, reviewed document imports, Streamlit report actions, recovery, proxy handling, pagination, and PDF downloads. |
| Coverage Report | Combines unit and integration coverage and requires 90% independently for backend and frontend. Both reports are published even if one threshold fails. |
| Build Wheel | Builds a candidate wheel after checks pass on branch pushes, PRs targeting `main`, and manual runs on `main`. |
| Validate Wheel | Follows every successful wheel build. Installs the wheel on Ubuntu, Windows, and both Apple Silicon and Intel macOS runners with Python 3.12, performs real PNG/PDF recognition, and checks saving a draft and exporting a PDF. |
| Upload Validated Wheel | Adds the versioned ZIP after all wheel validations pass, only on pushes or manual runs on `main`. |

Linting, formatting, security checks, unit tests, and integration tests run in
parallel. Coverage waits for both test jobs. The wheel build waits for coverage
and all other checks to pass. Branch pushes build and upload `app-wheel-candidate`.
Every successful wheel build triggers the four parallel validation jobs,
including builds from pushes to release-candidate and feature branches.
PRs targeting other branches skip wheel jobs in the PR run; their branch-push
runs still build and validate the candidate. The final versioned artifact
upload runs only on pushes to `main` (including PR merges) and manual runs on
`main`. Other runs retain the candidate artifact for validation.
The regular pipeline uses synthetic data and mocks
Ollama responses where needed, so it runs without Ollama or a GPU. View the
results under **Actions → CI Pipeline**.

To prepare a release, run **CI Pipeline** manually on `main`. After the wheel
checks pass, download `dap-app-<version>` from **Artifacts** and extract the
`.whl` for the GitHub Release.

Before publishing a release, verify the final commit on `main` with both workflows.
Enable the optional DAP quality cases in **Live Ollama Test**. CI uses
`qwen3:4b`, while the app defaults to `qwen3:8b`; also review representative
drafts locally with the model you intend to demonstrate.

Install the validated wheel in a separate environment and walk through
creation, saving, reopening, editing, approval, and PDF export. Check backend
and Ollama outage recovery, and verify that unsaved browser form edits survive
status-panel checks and automatic refreshes. Tag the verified commit with its release version
and attach its validated wheel to the GitHub Release. The workflows upload
artifacts; they do not create a release or publish to a package registry.

### Live Ollama CI Pipeline

```mermaid
flowchart TD
    Start["Manually run Live Ollama Test"]
    Start --> Ubuntu["Ubuntu smoke test"]
    Start --> Windows["Windows smoke test"]
    Start --> Mac["Apple Silicon macOS smoke test"]
    Start --> IntelMac["Intel macOS smoke test"]
    Ubuntu --> Passed["All smoke tests pass"]
    Windows --> Passed
    Mac --> Passed
    IntelMac --> Passed
    Passed -->|"If quality tests are selected"| Quality["Ubuntu DAP quality checks and request timings"]
    Quality --> Evidence["Summary and downloadable drafts, timings, and review checklist"]

    classDef trigger fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef smoke fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef quality fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px

    class Start trigger
    class Ubuntu,Windows,Mac,IntelMac,Passed smoke
    class Quality,Evidence quality
```

To check actual model output, go to **Actions → Live Ollama Test → Run workflow**.
The [live workflow](.github/workflows/live-ollama.yml) is started manually and
runs Ollama with `qwen3:4b`. It has two kinds of tests: smoke tests for basic
compatibility and optional quality tests for generated report content.

The four environment smoke jobs cover Ubuntu, Windows, Apple Silicon macOS,
and Intel macOS, verifying real generation, saving, and retrieval.
When selected, the Ubuntu quality job follows after all four pass and records
per-case response times alongside the ten content checks. Available quality
results are uploaded even when an assertion fails.

The quality job shows named steps for Python setup, dependencies, cache restore,
Ollama installation, evaluation, summary publication, evidence upload, and
failure diagnostics. The smoke and quality jobs share the same installation
and execution scripts. The ten cases, pass/fail checks, and timing scope stay
the same.

See the [AI evaluation guide](docs/AI-EVALUATION.md) for the smoke-test procedure,
case-by-case criteria, supporting test groups, timing methodology, archived
results, and human-review instructions. The checks are targeted regression
checks, not an overall AI accuracy score. CI evaluates `qwen3:4b`; review
`qwen3:8b` separately when using the app's default model.

The guide also links five [screenshot-based exploratory cases](docs/AI-EVALUATION.md#screenshot-based-exploratory-cases)
with developer evaluations of DAP organization and information retention.
These manual examples are separate from the ten CI cases. Archived runs retain
both failures and passes so prompt and assertion changes can be reviewed.

### Run Python checks locally

From the repository root, use your Python 3.12 virtual environment:

```shell
python -m pip install -r requirements.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest tests/unit -v
python -m pytest tests/integration -v
```

For live model tests on your own machine, follow the
[backend test instructions](src/documentation_assistant/backend/README.md#tests).

## References

Official repositories and documentation for the tools used in this project:

- [Ollama](https://github.com/ollama/ollama) — Running local language models for DAP draft generation.
- [Streamlit documentation](https://docs.streamlit.io/) — Building the frontend, forms, and report review screens.
- [FastAPI documentation](https://fastapi.tiangolo.com/) — Creating backend API endpoints and handling requests.
- [SQLite documentation](https://www.sqlite.org/docs.html) — Storing and retrieving reports locally.
- [Pydantic documentation](https://docs.pydantic.dev/latest/) — Defining data models and validating report inputs.
- [HTTPX documentation](https://www.python-httpx.org/) — Sending HTTP requests between application components.
- [ReportLab documentation](https://docs.reportlab.com/) — Generating PDF report content.
- [pypdf documentation](https://pypdf.readthedocs.io/en/stable/) — Working with PDF files and templates.
- [pytest documentation](https://docs.pytest.org/en/stable/) — Writing and running automated tests.
- [GitHub Actions documentation](https://docs.github.com/en/actions) — Configuring CI workflows and automated checks.
- [Ruff documentation](https://docs.astral.sh/ruff/) — Checking Python code quality and formatting.

## Release 1.2.1

See the [changelog](CHANGELOG.md#121) for patch details and upgrade notes.

- **Intel Mac dependency compatibility.** Pin ONNX Runtime to 1.23.2 on every
  platform, providing a Python 3.12 package for Intel Macs on macOS 13 or newer.
- **Validation after every build.** Run the four installed-wheel checks after
  every successful build, including non-main branch pushes. Final versioned
  uploads remain limited to pushes and manual runs on `main`.
- **Intel Mac live smoke test.** Add Intel macOS to the Live Ollama matrix;
  optional Ubuntu quality evaluation waits for all four smoke jobs.

## Release 1.2.0

See the [changelog](CHANGELOG.md) for the changes since `1.1.0` and upgrade notes.

- **Local document import.** Extract text from PNG, JPEG, and PDF documents
  without Ollama. Review and correct the text before adding it to Session Notes.
- **Explicit insertion.** Append to existing notes or replace them while keeping
  Session Details. Importing does not save or generate a report automatically.
- **Bounded extraction.** File, page, pixel, output, and processing-time limits
  protect the local workflow. Extracted notes must fit the 4,000-character limit.
- **Recognition input/output fixes.** Preserve transparent-image text and return
  UTF-8 results regardless of the Windows pipe encoding.
- **Refined DAP prompt.** Updated guidance covers personal-name replacement,
  specific safety denials, intervention responses, and conditional or undecided
  next steps. Generated drafts still require human review.
- **Expanded CI checks.** Scan backend and frontend code, enforce separate 90%
  coverage thresholds, and build candidate wheels on branch pushes. Installed-wheel
  validation includes real PNG/PDF recognition on the configured OS matrix.
- **AI evaluation evidence.** The optional live job records response times and
  selected quality checks, with downloadable drafts and review worksheets.
  Archived CI results and five screenshot-based cases document outcomes and limits.
- **Existing workflows retained.** Manual drafting, AI-assisted generation,
  report review, and PDF export continue without adding user accounts.

## Future Improvements

- **Containerization with Docker Compose.** Run the Streamlit frontend,
  FastAPI backend, and Ollama as separate containers on one machine.
