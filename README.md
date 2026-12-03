# DAP Documentation Assistant

AI-powered documentation assistant for school social workers, developed as a UMGC CMSC 495 capstone project.

### Group 6
- **Oliver Sung** — Lead Architect
- **Robert Williams** — Interface Designer
- **Mikia Robinson** — Integration Lead

## Quick Start

[Watch the earlier 1.1.0 demo (does not show OCR)](https://github.com/OllieOzzy/cmsc495-social-worker-ai-assistant/releases/download/1.1.0/demo110.mp4)

Install Python 3.12, then download `dap_app-1.2.0-py3-none-any.whl` from the
**Assets** section of the [GitHub release](https://github.com/OllieOzzy/cmsc495-social-worker-ai-assistant/releases).
Save the wheel in a folder you want to use for the app and open a terminal in that folder.

### Windows PowerShell

If you need Python 3.12, install the Python Install Manager, open a new
PowerShell window, and run `py install 3.12`. [Python Install Manager guide](https://docs.python.org/3/using/windows.html#python-install-manager)

Once `py -3.12 --version` shows Python 3.12, run the commands below. If
`python --version` already shows Python 3.12, you can use
`python -m venv .venv` for the first command instead.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\dap_app-1.2.0-py3-none-any.whl
.\.venv\Scripts\dap-assistant.exe
```

### macOS and Linux

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install ./dap_app-1.2.0-py3-none-any.whl
./.venv/bin/dap-assistant
```

Open `http://127.0.0.1:8501` in your browser. Choose **Written by hand** to get
started. For **AI-assisted draft**, start Ollama and install the default model
with `ollama pull qwen3:8b`. Follow the [local Ollama setup guide](docs/LOCAL-OLLAMA-SETUP.md)
for platform-specific instructions.

The app saves reports in `data/dap.db` under the folder where you launched it.
Press **Ctrl+C** in the launch terminal to stop the app.

### Upgrade from 1.0.0 or 1.1.0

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

In 1.2.0, **Import document** accepts PNG, JPEG, and PDF files.
Extract text locally, correct the preview, then explicitly append it to or replace
Session Notes. Ollama is not required for extraction or manual drafting.
See the [document import guide](docs/DOCUMENT-IMPORT.md) for setup, limits, and
handwriting limitations. This version does not require login or user accounts.

## 🗂️ Repository Structure

```text
📁 cmsc495-social-worker-ai-assistant/
├── 📄 README.md
├── 📄 CHANGELOG.md
├── ⚙️ pyproject.toml
├── 📄 requirements.txt
├── ⚙️ .gitattributes
├── ⚙️ .gitignore
├── 📁 .github/
│   ├── 📁 actions/
│   │   └── 📁 setup-live-ollama/
│   │       └── ⚙️ action.yml
│   └── 📁 workflows/
│       ├── ⚙️ ci.yml
│       └── ⚙️ live-ollama.yml
├── 📁 docs/
│   ├── 📄 LOCAL-OLLAMA-SETUP.md
│   ├── 📄 DOCUMENT-IMPORT.md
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
    Candidate --> ValidateEligible{"PR to main, push to main,<br/>or manual run on main?"}
    ValidateEligible -->|"Yes"| Windows["Validate on Windows"]
    ValidateEligible -->|"Yes"| Linux["Validate on Ubuntu"]
    ValidateEligible -->|"Yes"| Mac["Validate on macOS"]
    ValidateEligible -->|"Other branch push"| CandidateReady["Candidate ready; skip validation"]

    Windows --> Validated["All three wheel validations pass"]
    Linux --> Validated
    Mac --> Validated
    Validated --> ReleaseEligible{"Push or manual run<br/>on main?"}
    ReleaseEligible -->|"Yes"| Upload["Upload dap-app-1.2.0.zip"]
    ReleaseEligible -->|"Pull request"| Ready["PR wheel validation complete"]

    classDef trigger fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef checks fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef build fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95,stroke-width:2px
    classDef validation fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef decision fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px
    classDef artifact fill:#DCFCE7,stroke:#15803D,color:#14532D,stroke-width:2px

    class Start,Skip,Ready,CandidateReady trigger
    class Checks,Unit,Integration,Coverage checks
    class Build build
    class Windows,Linux,Mac,Validated validation
    class Eligible,ValidateEligible,ReleaseEligible decision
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
| Validate Wheel | Installs the wheel on Ubuntu, Windows, and macOS with Python 3.12, performs real PNG/PDF recognition, and checks saving a draft and exporting a PDF. |
| Upload Validated Wheel | Adds the versioned ZIP after all three validations pass, only on pushes or manual runs on `main`. |

Linting, formatting, security checks, unit tests, and integration tests run in
parallel. Coverage waits for both test jobs. The wheel build waits for coverage
and all other checks to pass. Branch pushes build and upload `app-wheel-candidate`.
Cross-platform validation runs on pull requests targeting `main`, pushes to
`main` (including PR merges), and manual runs on `main`. Other branch pushes
skip validation; PRs targeting other branches skip wheel jobs in the PR run.
The final versioned artifact upload runs only on pushes and manual runs on
`main`; PR runs upload a candidate wheel only for cross-platform validation.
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
    Start --> Mac["macOS smoke test"]
    Ubuntu --> Passed["All smoke tests pass"]
    Windows --> Passed
    Mac --> Passed
    Passed -->|"If quality tests are selected"| Quality["Ubuntu DAP quality checks and request timings"]
    Quality --> Evidence["Summary and downloadable drafts, timings, and review checklist"]

    classDef trigger fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef smoke fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef quality fill:#FEF3C7,stroke:#B45309,color:#78350F,stroke-width:2px

    class Start trigger
    class Ubuntu,Windows,Mac,Passed smoke
    class Quality,Evidence quality
```

To check actual model output, go to **Actions → Live Ollama Test → Run workflow**.
The [live workflow](.github/workflows/live-ollama.yml) is started manually and
runs Ollama with `qwen3:4b`. It has two kinds of tests: smoke tests for basic
compatibility and optional quality tests for generated report content.

#### Smoke tests on Ubuntu, Windows, and macOS

The workflow starts three independent jobs in parallel, one for each operating
system. Each job uses the [shared setup action](.github/actions/setup-live-ollama/action.yml)
to install Python dependencies, restore cached Ollama and model files when
available, and download missing files. New Ollama downloads are checked against
a SHA-256 checksum. The action starts a real Ollama server on the runner and
preloads the model before running the test.

The [smoke test](tests/llm/test_live_ollama.py) then checks the following workflow:

1. Create a temporary SQLite database and a FastAPI app instance using the real
   backend code. FastAPI's test client calls the app inside the test process;
   no separate backend web server is needed.
2. Send synthetic session notes to `/reports/generate`. The backend calls the
   real Ollama server using the app's 240-second request timeout.
3. Check that the request succeeds and returns an unapproved draft with nonempty
   Data, Assessment, and Plan sections. For these notes, the Plan must say
   `Not documented.` because no follow-up plan was provided.
4. Create a new app instance using the same temporary database and retrieve the
   report by its ID. Check that the notes and generated sections were saved
   correctly, the status is still `draft`, and no approval timestamp is set.

Running this same test on all three systems helps catch differences in setup,
paths, startup commands, and backend integration. It verifies more than whether
Ollama starts: the app must generate, save, and retrieve a draft successfully.
Each job has its own temporary environment and database; it does not use your
local reports or deploy a permanent service. The test does not exercise the
Streamlit interface or fully evaluate report quality.

#### Optional DAP quality tests

Select **Run Ubuntu DAP quality cases with timings and review artifacts** when
starting the workflow. After all three smoke tests pass, the Ubuntu job runs ten
synthetic cases and measures the existing generation requests. It publishes a
summary and uploads drafts, per-case timings, environment/model details, pytest
results, and blank human-review columns, including completed failed attempts.
Timing is informational; failed requests and quality assertions still fail the job.

These are targeted regression checks, not an overall AI accuracy score. Timings
cover different inputs after CI model preload, not cold starts or repeated trials.
Review the saved drafts manually and keep the `qwen3:4b` CI results separate from
local `qwen3:8b` evaluations. See the [AI evaluation guide](docs/AI-EVALUATION.md)
for instructions, artifact contents, and measurement limitations.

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
- **Expanded CI checks.** Scan backend and frontend code, enforce separate 90%
  coverage thresholds, and build candidate wheels on branch pushes. Installed-wheel
  validation includes real PNG/PDF recognition on the configured OS matrix.
- **Existing workflows retained.** Manual drafting, AI-assisted generation,
  report review, and PDF export continue without adding user accounts.

## Future Improvements

- **Containerization with Docker Compose.** Run the Streamlit frontend,
  FastAPI backend, and Ollama as separate containers on one machine.
