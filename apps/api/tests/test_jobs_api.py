from __future__ import annotations

import uuid
from unittest.mock import MagicMock

from fastapi.testclient import TestClient


def test_post_jobs_returns_202_and_job_id(client: TestClient, mock_dispatch: MagicMock) -> None:
    response = client.post(
        "/api/v1/jobs",
        json={"numbers": [1, 2, 3], "operation": "square"},
    )
    assert response.status_code == 202
    body = response.json()
    assert "jobId" in body
    uuid.UUID(body["jobId"])
    mock_dispatch.assert_called_once()


def test_get_job_returns_progress_and_tasks(client: TestClient, seeded_job: uuid.UUID) -> None:
    response = client.get(f"/api/v1/jobs/{seeded_job}")
    assert response.status_code == 200
    data = response.json()
    assert data["progress"]["total"] == 3
    assert data["progress"]["completed"] == 0
    assert len(data["tasks"]) == 3


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_ready(client: TestClient) -> None:
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_get_job_unknown_returns_404(client: TestClient) -> None:
    response = client.get(f"/api/v1/jobs/{uuid.uuid4()}")
    assert response.status_code == 404


def test_post_jobs_rejects_empty_numbers(client: TestClient) -> None:
    response = client.post("/api/v1/jobs", json={"numbers": [], "operation": "square"})
    assert response.status_code == 422


def test_post_jobs_rejects_unknown_operation(client: TestClient) -> None:
    response = client.post("/api/v1/jobs", json={"numbers": [1], "operation": "triple"})
    assert response.status_code == 422
