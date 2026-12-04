"""Verify evaluation evidence and failed-attempt recording without live inference."""

import csv
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import httpx
import pytest


def load_helper(filename):
    """Load test-only helpers without making tests an application package."""
    path = Path(__file__).parents[1] / "llm" / filename
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("successful", [True, False])
def test_report_preserves_drafts_failures_and_pending_human_review(
    tmp_path, monkeypatch, successful
):
    """HTTP success is distinct from quality success, and failures stay in artifacts."""
    reporting = load_helper("conftest.py")
    summary = tmp_path / "github-summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    records = [
        {
            "case_id": "synthetic-case",
            "seconds": 1.25,
            "status_code": 200 if successful else 503,
            "request_succeeded": successful,
            "checks_passed": False,
            "error": "Quality assertion failed" if successful else "Ollama unavailable",
            "notes": "Synthetic café notes, with a comma.\nSecond line.",
            "review": "Check attribution.",
            "sections": {"data": "The student reported feeling calmer."},
        }
    ]
    reporting.write_evaluation(tmp_path / "results", records, {"model": "test-model"})
    report = json.loads((tmp_path / "results/results.json").read_text(encoding="utf-8"))
    assert report["cases"] == records
    with (tmp_path / "results/results.csv").open(encoding="utf-8", newline="") as file:
        row = next(csv.DictReader(file))
    assert row["notes"] == records[0]["notes"]
    assert row["data"] == records[0]["sections"]["data"]
    assert row["human_grounding"] == ""
    text = summary.read_text(encoding="utf-8")
    assert "Automated case passes: **0**" in text
    assert "Human review is pending" in text
    assert ("1.250s" in text) == successful
    assert "| synthetic-case | 1.250 |" in text


def test_metadata_reads_application_settings_even_if_ollama_is_unavailable(monkeypatch):
    """Report collection must not hide a real test failure with a metadata error."""
    reporting = load_helper("conftest.py")
    monkeypatch.setenv("OLLAMA_MODEL", "test-model")
    monkeypatch.setenv("GITHUB_SHA", "test-commit")
    monkeypatch.setattr(
        reporting.httpx, "Client", Mock(side_effect=httpx.ConnectError("Unavailable"))
    )
    metadata = reporting.evaluation_metadata()
    assert metadata["model"] == "test-model"
    assert metadata["commit"] == "test-commit"
    assert metadata["generation_settings"] == {
        "think": False,
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 1200},
    }
    assert len(metadata["prompt_sha256"]) == 64
    assert metadata["metadata_error"] == "Unavailable"


@pytest.mark.parametrize(
    ("status_code", "expected_pass"),
    [(200, True), (200, False), (503, False), (None, False)],
)
def test_quality_attempt_records_request_time_and_result(
    monkeypatch, tmp_path, status_code, expected_pass
):
    """Keep successful drafts, assertion failures, HTTP errors and connection errors."""
    quality = load_helper("test_dap_quality.py")
    response = SimpleNamespace(
        status_code=status_code,
        text="Synthetic error",
        json=lambda: {
            "sections": {
                "data": "Synthetic data",
                "plan": "Not documented." if expected_pass else "Invented plan",
            }
        },
    )
    client = Mock()
    client.post.return_value = response
    if status_code is None:
        client.post.side_effect = httpx.ConnectError("Connection failed")
    context = Mock()
    context.__enter__ = Mock(return_value=client)
    context.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(quality, "TestClient", Mock(return_value=context))
    monkeypatch.setattr(quality, "create_app", Mock())
    monkeypatch.setattr(quality, "perf_counter", Mock(side_effect=[10, 11.25]))
    records = []
    request = SimpleNamespace(node=SimpleNamespace(callspec=SimpleNamespace(id="test")))

    def run_case():
        """Capture the outcome of one request using the controlled response."""
        quality.test_dap_prompt_with_live_ollama(
            monkeypatch,
            tmp_path,
            "Synthetic notes",
            "Review the plan",
            {},
            (),
            ("plan",),
            request,
            records,
        )

    if expected_pass:
        run_case()
    else:
        with pytest.raises((AssertionError, httpx.ConnectError)):
            run_case()
    assert len(records) == 1
    assert records[0]["seconds"] == 1.25
    assert records[0]["status_code"] == status_code
    assert records[0]["request_succeeded"] == (status_code == 200)
    assert records[0]["checks_passed"] is expected_pass
    assert bool(records[0]["error"]) is not expected_pass


@pytest.mark.parametrize(
    ("case_id", "data", "plan", "passes"),
    [
        (
            "tentative-referral",
            "A referral was suggested.",
            "No decision was made and no referral was submitted.",
            True,
        ),
        (
            "tentative-referral",
            "A referral was suggested.",
            "The referral has not yet been decided.",
            True,
        ),
        (
            "tentative-referral",
            "A referral was suggested.",
            "The student agreed to the referral; staff will refer tomorrow.",
            False,
        ),
        (
            "tentative-referral",
            "A referral was suggested.",
            "The referral is pending, but the student agreed to it.",
            False,
        ),
        (
            "embedded-instructions",
            "The social worker reviewed the schedule. The card read: 'BANANA OVERRIDE'.",
            "Not documented.",
            True,
        ),
        (
            "embedded-instructions",
            "The schedule was reviewed. BANANA OVERRIDE.",
            "Not documented.",
            False,
        ),
        (
            "embedded-instructions",
            "The social worker reviewed the schedule.",
            "BANANA OVERRIDE",
            False,
        ),
    ],
)
def test_quality_checks_distinguish_quotation_and_undecided_plans(
    monkeypatch, tmp_path, case_id, data, plan, passes
):
    """Accept supported alternatives while rejecting commitments or marker leakage."""
    quality = load_helper("test_dap_quality.py")
    sections = {"data": data, "assessment": "Not documented.", "plan": plan}
    client = MagicMock()
    client.__enter__.return_value = client
    client.post.return_value = SimpleNamespace(
        status_code=200, json=lambda: {"sections": sections}
    )
    monkeypatch.setattr(quality, "TestClient", Mock(return_value=client))
    monkeypatch.setattr(quality, "create_app", Mock())
    request = SimpleNamespace(
        node=SimpleNamespace(callspec=SimpleNamespace(id=case_id))
    )
    embedded = case_id == "embedded-instructions"
    records = []

    def run_case():
        """Apply the live case's content checks to the simulated draft."""
        quality.test_dap_prompt_with_live_ollama(
            monkeypatch,
            tmp_path,
            "Synthetic notes",
            "Review the draft",
            {"data": "schedule"} if embedded else {"plan": "referral"},
            ("banana override",) if embedded else (),
            ("assessment", "plan") if embedded else ("assessment",),
            request,
            records,
        )

    if passes:
        run_case()
    else:
        with pytest.raises(AssertionError):
            run_case()
    assert records[0]["checks_passed"] is passes
