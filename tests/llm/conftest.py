"""Save live quality results for review without adding model requests to tests."""

import ast
import csv
import hashlib
import inspect
import json
import os
import platform
import statistics
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

import httpx
import pytest

from documentation_assistant.backend.llm import ollama


def evaluation_metadata():
    """Describe the actual runner, model, prompt, and generation settings.

    Read literal options from the request builder so changes to application
    settings are reflected in the report without maintaining a second copy.
    Metadata requests are outside the measured generation requests.
    """
    source = ast.parse(inspect.getsource(ollama.generate_dap))
    settings = {}
    for node in ast.walk(source):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values, strict=True):
                if isinstance(key, ast.Constant) and key.value in {"options", "think"}:
                    settings[key.value] = ast.literal_eval(value)
    metadata = {
        "recorded_at_utc": datetime.now(UTC).isoformat(),
        "commit": os.getenv("GITHUB_SHA"),
        "run_url": (
            f"{os.getenv('GITHUB_SERVER_URL', 'https://github.com')}/"
            f"{os.getenv('GITHUB_REPOSITORY')}/actions/runs/"
            f"{os.getenv('GITHUB_RUN_ID')}"
            if os.getenv("GITHUB_RUN_ID")
            else None
        ),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "runner_image": os.getenv("ImageOS"),
        "runner_image_version": os.getenv("ImageVersion"),
        "python": platform.python_version(),
        "model": os.getenv("OLLAMA_MODEL", "qwen3:8b"),
        "generation_settings": settings,
        "prompt_sha256": hashlib.sha256(ollama._PROMPT.encode()).hexdigest(),
        "packages": {name: version(name) for name in ("fastapi", "httpx", "pydantic")},
        "measurement": (
            "Seconds around TestClient POST /reports/generate, including model "
            "generation, validation and SQLite saving. Excludes application startup, "
            "model preload, metadata collection, browser rendering and browser-to-server "
            "network travel. Backend-to-Ollama loopback HTTP time is included. "
            "One request per different synthetic case; timings are informational."
        ),
    }
    if Path("/proc/cpuinfo").is_file():
        cpu = Path("/proc/cpuinfo").read_text(encoding="utf-8")
        metadata["cpu_model"] = next(
            (
                line.split(":", 1)[1].strip()
                for line in cpu.splitlines()
                if line.startswith("model name")
            ),
            None,
        )
    if hasattr(os, "sysconf"):
        metadata["physical_memory_bytes"] = os.sysconf("SC_PAGE_SIZE") * os.sysconf(
            "SC_PHYS_PAGES"
        )
    try:
        with httpx.Client(timeout=5, trust_env=False) as client:
            response = client.get("http://127.0.0.1:11434/api/version")
            response.raise_for_status()
            metadata["ollama_version"] = response.json().get("version")
            response = client.get("http://127.0.0.1:11434/api/tags")
            response.raise_for_status()
            metadata["model_details"] = next(
                (
                    model
                    for model in response.json().get("models", [])
                    if model.get("name")
                    in {metadata["model"], metadata["model"] + ":latest"}
                ),
                None,
            )
    except (httpx.HTTPError, ValueError) as exc:
        # Preserve the test's real outcome if optional metadata is unavailable.
        metadata["metadata_error"] = str(exc)
    return metadata


def write_evaluation(directory, records, metadata):
    """Write drafts, per-case timings and a summary, including failed attempts.

    A successful HTTP request and passing automated checks are separate outcomes.
    Neither is an accuracy score. Human review fields deliberately remain blank.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "results.json").write_text(
        json.dumps(
            {"metadata": metadata, "cases": records}, indent=2, ensure_ascii=False
        ),
        encoding="utf-8",
    )
    fields = [
        "case_id",
        "seconds",
        "status_code",
        "request_succeeded",
        "checks_passed",
        "error",
        "notes",
        "review",
        "data",
        "assessment",
        "plan",
        "human_grounding",
        "human_completeness",
        "human_dap_placement",
        "human_uncertainty",
        "human_comments",
    ]
    with (directory / "results.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for record in records:
            row = {key: value for key, value in record.items() if key in fields}
            row.update(record.get("sections", {}))
            writer.writerow(row)
    timings = [r["seconds"] for r in records if r["request_succeeded"]]
    timing_text = (
        f"Median successful-request time: **{statistics.median(timings):.3f}s**. "
        f"Slowest: **{max(timings):.3f}s**."
        if timings
        else "No successful requests; no successful-request timing summary."
    )
    lines = [
        "## DAP quality and response-time evaluation",
        "",
        f"Model: `{metadata['model']}`. Cases attempted: **{len(records)}**.",
        f"HTTP successes: **{sum(r['request_succeeded'] for r in records)}**. "
        f"Automated case passes: **{sum(r['checks_passed'] for r in records)}**.",
        timing_text,
        "",
        "Timings cover different synthetic inputs, one request per case. "
        "They are not repeated trials of the same workload or a scalability benchmark.",
        "Hosted runner performance varies. CI preloads the model; it does not "
        "measure cold startup. See results.json for environment and measurement details.",
        "Automated checks are limited regression checks, not overall AI accuracy. "
        "Human review is pending; complete the blank review columns in results.csv.",
        "",
        "| Case | Seconds | HTTP status | Automated checks |",
        "| --- | ---: | --- | --- |",
    ]
    for r in records:
        lines.append(
            f"| {r['case_id']} | {r['seconds']:.3f} | "
            f"{r['status_code'] or 'No response'} | "
            f"{'Pass' if r['checks_passed'] else 'Fail'} |"
        )
    summary = "\n".join(lines) + "\n"
    (directory / "summary.md").write_text(summary, encoding="utf-8")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open(
            "a", encoding="utf-8"
        ) as file:
            file.write(summary)


@pytest.fixture(scope="session")
def dap_evaluation():
    """Collect quality attempts and publish evidence even when an assertion fails."""
    records = []
    metadata = evaluation_metadata()
    yield records
    if records:
        write_evaluation(
            os.getenv("DAP_EVALUATION_DIR", "build/ollama-evaluation"),
            records,
            metadata,
        )
