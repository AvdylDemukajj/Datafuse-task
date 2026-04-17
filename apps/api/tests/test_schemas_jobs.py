from __future__ import annotations

import uuid

import pytest
from pydantic import ValidationError

from app.schemas.jobs import CreateJobRequest, JobStatusResponse, ResultModel


def test_create_job_request_accepts_valid_payload() -> None:
    req = CreateJobRequest(numbers=[1, 2], operation="double")
    assert req.numbers == [1, 2]
    assert req.operation == "double"


@pytest.mark.parametrize(
    ("payload", "err_field"),
    [
        ({"numbers": [], "operation": "square"}, "numbers"),
        ({"numbers": [1] * 51, "operation": "square"}, "numbers"),
        ({"numbers": [1], "operation": "triple"}, "operation"),
    ],
)
def test_create_job_request_rejects_invalid_payload(payload: dict, err_field: str) -> None:
    with pytest.raises(ValidationError) as excinfo:
        CreateJobRequest.model_validate(payload)
    fields = {e["loc"][-1] for e in excinfo.value.errors()}
    assert err_field in fields


def test_result_model_sum_alias_roundtrip() -> None:
    m = ResultModel.model_validate({"items": [1, 4, 9], "sum": 14})
    assert m.items == [1, 4, 9]
    assert m.aggregate_sum == 14
    dumped = m.model_dump(mode="json", by_alias=True)
    assert dumped["sum"] == 14


def test_job_status_response_serializes_job_id() -> None:
    jid = uuid.uuid4()
    from datetime import UTC, datetime

    now = datetime.now(UTC)
    resp = JobStatusResponse(
        job_id=jid,
        status="queued",
        submitted_at=now,
        progress={"total": 1, "completed": 0},
        tasks=[],
    )
    out = resp.model_dump(mode="json", by_alias=True)
    assert out["jobId"] == str(jid)
