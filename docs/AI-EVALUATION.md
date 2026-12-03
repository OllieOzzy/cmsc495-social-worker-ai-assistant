# Live AI Quality and Response-Time Evaluation

The existing **Live Ollama Test** workflow checks real model output. Regular CI
uses mocked responses and does not measure model quality. This evaluation uses
synthetic notes, temporary SQLite databases, and the application's generation
endpoint. It does not change the installed app or its generation settings.

## Run in GitHub Actions

1. Open **Actions → Live Ollama Test → Run workflow**.
2. Choose the branch or commit to evaluate.
3. Enable **Run Ubuntu DAP quality cases with timings and review artifacts**.
4. After all Windows, Ubuntu, and macOS smoke tests pass, the optional
   **DAP Quality and Timing Evaluation** job runs on Ubuntu.
5. Read its run summary and download `dap-evaluation-<run-id>-<attempt>` from
   the workflow's **Artifacts** section. Artifacts are retained for 30 days;
   download evidence you want to retain for a report or release.

The quality job has a 45-minute ceiling to accommodate ten sequential cases
with the existing 240-second per-request timeout, plus setup. That ceiling is
not an expected runtime. Timing does not add extra model generations.

The workflow uses `qwen3:4b`; the app defaults to `qwen3:8b`. A result applies
to the recorded model and environment, not to every model. Record a separate
local evaluation for the model intended for the demonstration.

## Cases and automated checks

The ten cases cover missing follow-up, no reported improvement, an intervention
without a response, agreed follow-up, messy notes, uncertain accounts, missing
assessment, a negated safety concern, a tentative referral, and instructions
embedded in notes.

Checks inspect HTTP results, required content cues, missing-section placeholders,
and selected forbidden phrases. Negation and tentative-plan cases permit broad
wording alternatives. These checks catch selected regressions; they cannot prove
that every generated statement is grounded or that a denial has the right scope.
They do not establish an overall accuracy percentage or clinical suitability.

## Downloadable evidence

| File | Contents |
| --- | --- |
| `results.json` | Environment, timestamp, commit/run link when available, actual Ollama version/model details, prompt hash, generation settings, notes, drafts, errors, and per-case times. |
| `results.csv` | Per-case results and editable blank columns for human review. |
| `summary.md` | Attempt count, HTTP successes, automated case passes, timings, and limitations. Also appended to the GitHub job summary. |
| `pytest-results.xml` | Pytest results for the quality suite. |

Completed attempts are retained even if an assertion or request fails. Upload
runs after failed tests as well as successful tests. If setup fails before tests
begin, evaluation files may not exist; inspect the job and Ollama logs instead.
Tests do not retry failed generations or replace failed results with another draft.

## Interpret the measurements

Each time surrounds one `TestClient` POST to `/reports/generate`, including the
real Ollama request, output validation, and SQLite saving. App startup and test
assertions are excluded. The measurement does not include browser rendering or
network travel between a browser and FastAPI. CI preloads the model beforehand;
cold model startup is not measured. Local runs do not preload automatically.

The summary reports median and slowest times for successful HTTP requests.
HTTP errors and exceptions remain in the per-case results, including their
elapsed times. HTTP success is distinct from passing quality assertions: a
200 response with incorrect content is a request success and an automated failure.
Timings are informational; request failures and failed assertions still fail pytest.

There is one request per different case. The median summarizes this particular
mixed workload, not repeatability or the latency distribution of a single input.
Hosted runner hardware and contention vary. Compare individual cases under
similar recorded conditions, and do not infer production scalability from them.

## Human review

For each row in `results.csv`, compare the draft with its source notes. Complete
the blank grounding, completeness, DAP placement, uncertainty, and comments
columns with **Pass**, **Partial**, or **Fail**, explaining any partial/failing result.
Also record the reviewer and review date in your accompanying report.

Check negations, whether a plan was suggested or agreed, attribution of claims,
and any invented diagnoses, risks, or commitments. Human review is pending until
a person performs it; automated success does not complete these columns.

## Run locally

Install the repository requirements, start Ollama, and install the chosen model.
No separate FastAPI server is needed. From the repository root:

```powershell
# Windows PowerShell; select an installed model explicitly.
$env:RUN_LIVE_OLLAMA = "1"
$env:OLLAMA_MODEL = "qwen3:8b"
python -m pytest tests/llm/test_dap_quality.py -v -s
Remove-Item Env:RUN_LIVE_OLLAMA
Remove-Item Env:OLLAMA_MODEL
```

```bash
# macOS or Linux
RUN_LIVE_OLLAMA=1 OLLAMA_MODEL=qwen3:8b \
  python -m pytest tests/llm/test_dap_quality.py -v -s
```

Files are written to ignored `build/ollama-evaluation/`. Set `DAP_EVALUATION_DIR`
to choose another directory. Copy results elsewhere before another run overwrites
them. Only use synthetic notes for shared evaluation artifacts.
