from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.job import Job
from app.repositories.job_repository import JobRepository
from app.tasks.aggregate import aggregate_results
from app.tasks.compute import compute_value
from app.tasks.dispatch import dispatch_job


def test_compute_unknown_operation_marks_job_failed_without_raising(db_session: Session) -> None:
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[5], operation="square")
    db_session.commit()
    tasks = repo.list_tasks_for_job_ordered(job.job_id)
    out = compute_value.run(str(job.job_id), str(tasks[0].id), 0, 5, "not_an_operation")
    assert out == 0
    db_session.expire_all()
    refreshed = repo.get_job_with_tasks(job.job_id)
    assert refreshed is not None
    assert refreshed.status == "failed"
    assert refreshed.tasks[0].status == "failed"


def test_compute_skips_when_job_already_failed(db_session: Session) -> None:
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1, 2], operation="square")
    db_session.commit()
    tasks = repo.list_tasks_for_job_ordered(job.job_id)
    repo.mark_task_failed(task_db_id=tasks[0].id, error_message="first failed")
    db_session.commit()

    out = compute_value.run(str(job.job_id), str(tasks[1].id), 1, 2, "square")
    assert out == 0
    db_session.expire_all()
    t1 = repo.list_tasks_for_job_ordered(job.job_id)[1]
    assert t1.status == "queued"


def test_aggregate_results_marks_failed_on_non_numeric_results(db_session: Session) -> None:
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1], operation="square")
    db_session.commit()
    result = aggregate_results.run([None], job_id=str(job.job_id))
    assert result["ok"] is False
    assert result["reason"] == "invalid_task_results"
    db_session.expire_all()
    j = repo.get_job_with_tasks(job.job_id)
    assert j is not None
    assert j.status == "failed"
    assert "aggregate_invalid" in (j.error_message or "")


def test_dispatch_invalid_job_id_is_noop(db_session: Session) -> None:
    dispatch_job.apply(args=["not-a-uuid"], throw=True)


def test_aggregate_results_no_op_when_job_failed(db_session: Session) -> None:
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1], operation="square")
    db_session.commit()
    repo.mark_job_failed(job_id=job.job_id, error_message="x")
    db_session.commit()

    result = aggregate_results.run([1], job_id=str(job.job_id))
    assert result["ok"] is False
    db_session.expire_all()
    j = repo.get_job_with_tasks(job.job_id)
    assert j is not None
    assert j.status == "failed"
    assert j.result is None


def test_dispatch_eager_completes_successful_job(db_session: Session) -> None:
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1, 2, 3], operation="square")
    db_session.commit()
    jid = job.job_id

    dispatch_job.apply(args=[str(jid)], throw=True)

    db_session.expire_all()
    finished = repo.get_job_with_tasks(jid)
    assert finished is not None
    assert finished.status == "succeeded"
    assert finished.result is not None
    assert finished.result["sum"] == 14
    assert all(t.status == "succeeded" for t in finished.tasks)


def test_dispatch_eager_marks_job_failed_when_compute_rejects_operation(db_session: Session) -> None:
    """Chord përfundon sepse compute nuk hedh më përjashtim; job-i duhet të jetë failed dhe aggregate nuk e suksesëson."""
    repo = JobRepository(db_session)
    job = repo.create_job(numbers=[1], operation="square")
    db_session.commit()
    row = db_session.get(Job, job.job_id)
    assert row is not None
    row.operation = "invalid_op_for_worker"
    db_session.commit()

    dispatch_job.apply(args=[str(job.job_id)], throw=True)

    db_session.expire_all()
    finished = repo.get_job_with_tasks(job.job_id)
    assert finished is not None
    assert finished.status == "failed"
    assert finished.result is None
