"""Exercise the local HTTP API and published request and response examples."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from auto_kit.api import MAX_REQUEST_BYTES, app
from auto_kit.paths import EXPECTED_PATTERNS

client = TestClient(app)
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_health_returns_fixture_safe_status() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "fixture_safe": True,
        "live_services_used": False,
    }


def test_patterns_lists_discovered_patterns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    response = client.get("/patterns")

    assert response.status_code == 200
    body = response.json()
    names = {pattern["name"] for pattern in body["patterns"]}
    assert names == EXPECTED_PATTERNS
    enabled = {pattern["name"] for pattern in body["patterns"] if pattern["api_run_enabled"]}
    assert enabled == {"webhook-router", "csv-to-crm", "lead-enrichment"}
    assert body["fixture_safe"] is True
    assert body["live_services_used"] is False


def test_pattern_detail_returns_workflow_metadata() -> None:
    response = client.get("/patterns/webhook-router")

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "webhook-router"
    assert body["fixture_safe"] is True
    assert body["live_services_used"] is False
    assert "description" in body


def test_run_supported_pattern_returns_validated_output_shape() -> None:
    response = client.post(
        "/patterns/webhook-router/run",
        json={"fixture_name": "default"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["pattern_name"] == "webhook-router"
    assert body["status"] == "passed"
    assert body["fixture_safe"] is True
    assert body["live_services_used"] is False
    assert body["validation_summary"] == {"passed": True, "fixture_name": "default"}
    assert isinstance(body["output"], dict)
    assert body["errors"] == []
    assert body["warnings"] == []


def test_run_unknown_pattern_returns_404() -> None:
    response = client.post("/patterns/not-real/run", json={"fixture_name": "default"})

    assert response.status_code == 404
    assert "Unknown pattern" in response.json()["detail"]


@pytest.mark.parametrize(
    "pattern", ["email-parser", "calendar-booking", "slack-alerts", "product-creative-pack"]
)
def test_run_unsupported_existing_pattern_returns_400(pattern: str) -> None:
    response = client.post(f"/patterns/{pattern}/run", json={"fixture_name": "default"})

    assert response.status_code == 400
    assert "not enabled for API runs" in response.json()["detail"]


@pytest.mark.parametrize("pattern", ["csv-to-crm", "webhook-router"])
def test_published_examples_match_actual_runs(
    pattern: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    request = EXAMPLES / "api-requests" / f"{pattern}-request.json"
    expected = EXAMPLES / "api-responses" / f"{pattern}-response.json"
    response = client.post(f"/patterns/{pattern}/run", json=json.loads(request.read_text()))

    assert response.status_code == 200
    assert response.json() == json.loads(expected.read_text())


def test_openapi_documents_the_default_fixture_only() -> None:
    operation = client.get("/openapi.json").json()["paths"]["/patterns/{pattern_name}/run"]["post"]
    body = operation["requestBody"]["content"]["application/json"]["schema"]
    assert set(body["properties"]) == {"fixture_name"}
    assert body["properties"]["fixture_name"]["default"] == "default"
    assert body["properties"]["fixture_name"]["enum"] == ["default"]
    assert body["additionalProperties"] is False


def test_run_rejects_custom_input_instead_of_silently_ignoring_it() -> None:
    response = client.post("/patterns/webhook-router/run", json={"input": {"event": "test"}})

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


def test_run_rejects_non_object_payload() -> None:
    response = client.post("/patterns/webhook-router/run", json=["not", "an", "object"])

    assert response.status_code == 422
    assert "object" in response.json()["detail"].lower()


def test_run_rejects_unsafe_pattern_name() -> None:
    response = client.post("/patterns/%2E%2E/run", json={"fixture_name": "default"})

    assert response.status_code == 422
    assert "pattern_name" in response.json()["detail"]


def test_run_rejects_unsafe_fixture_name() -> None:
    response = client.post("/patterns/webhook-router/run", json={"fixture_name": "../secret"})

    assert response.status_code == 422
    assert "fixture_name" in response.json()["detail"]


def test_run_rejects_unknown_fixture_name() -> None:
    response = client.post("/patterns/webhook-router/run", json={"fixture_name": "other"})

    assert response.status_code == 404
    assert "Unknown fixture" in response.json()["detail"]


def test_run_rejects_invalid_json() -> None:
    response = client.post(
        "/patterns/webhook-router/run",
        content="not-json",
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert "valid JSON" in response.json()["detail"]


@pytest.mark.parametrize("size, expected_status", [(64 * 1024, 200), (64 * 1024 + 1, 413)])
def test_run_enforces_request_size_limit(size: int, expected_status: int) -> None:
    assert MAX_REQUEST_BYTES == 64 * 1024
    response = client.post(
        "/patterns/lead-enrichment/run",
        content=b"{}".ljust(size),
        headers={"content-type": "application/json"},
    )

    assert response.status_code == expected_status
    if expected_status == 413:
        assert "too large" in response.json()["detail"]
    else:
        assert response.json()["validation_summary"] == {"passed": True, "fixture_name": "default"}
