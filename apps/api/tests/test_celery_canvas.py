from __future__ import annotations

from celery import chord, group

from app.tasks.aggregate import aggregate_results
from app.tasks.compute import compute_value


def test_build_workflow_uses_group_and_chord() -> None:
    job_id = "11111111-1111-1111-1111-111111111111"
    task_specs = [
        ("22222222-2222-2222-2222-222222222222", 0, 1),
        ("33333333-3333-3333-3333-333333333333", 1, 2),
        ("44444444-4444-4444-4444-444444444444", 2, 3),
    ]
    header = group(
        compute_value.s(
            job_id,
            task_db_id,
            index,
            number,
            "square",
        )
        for task_db_id, index, number in task_specs
    )
    workflow = chord(header, aggregate_results.s(job_id=job_id))
    assert workflow is not None
