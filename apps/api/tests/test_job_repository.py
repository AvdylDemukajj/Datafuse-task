from __future__ import annotations

from sqlalchemy.orm import Session

from app.repositories.job_repository import JobRepository


def test_create_job_persists_initial_status(db_session: Session) -> None:
    repository = JobRepository(db_session)
    job = repository.create_job(
        numbers=[1, 2, 3],
        operation="square",
    )
    db_session.commit()

    assert job.status == "queued"
    assert job.progress_total == 3
    assert job.progress_completed == 0
    tasks = repository.list_tasks_for_job_ordered(job.job_id)
    assert len(tasks) == 3


def test_mark_task_failed_sets_job_failed(db_session: Session) -> None:
    repository = JobRepository(db_session)
    job = repository.create_job(numbers=[1, 2], operation="double")
    db_session.commit()
    tasks = repository.list_tasks_for_job_ordered(job.job_id)
    repository.mark_task_failed(task_db_id=tasks[0].id, error_message="boom")
    db_session.commit()
    refreshed = repository.get_job_with_tasks(job.job_id)
    assert refreshed is not None
    assert refreshed.status == "failed"
    assert refreshed.error_message == "boom"
    assert refreshed.tasks[0].status == "failed"


def test_mark_task_succeeded_noop_when_job_already_failed(db_session: Session) -> None:
    repository = JobRepository(db_session)
    job = repository.create_job(numbers=[1, 2], operation="double")
    db_session.commit()
    tasks = repository.list_tasks_for_job_ordered(job.job_id)
    repository.mark_task_failed(task_db_id=tasks[0].id, error_message="first")
    db_session.commit()
    repository.mark_task_succeeded(task_db_id=tasks[1].id, output=42)
    db_session.commit()
    refreshed = repository.get_job_with_tasks(job.job_id)
    assert refreshed is not None
    assert refreshed.status == "failed"
    assert refreshed.progress_completed == 0
    assert refreshed.tasks[1].status != "succeeded"


def test_mark_task_succeeded_increments_progress(db_session: Session) -> None:
    repository = JobRepository(db_session)
    job = repository.create_job(numbers=[10], operation="double")
    db_session.commit()
    tasks = repository.list_tasks_for_job_ordered(job.job_id)
    task_id = tasks[0].id

    repository.mark_task_succeeded(task_db_id=task_id, output=20)
    db_session.commit()

    refreshed = repository.get_job_with_tasks(job.job_id)
    assert refreshed is not None
    assert refreshed.progress_completed == 1
    assert refreshed.tasks[0].output == 20


def test_mark_task_succeeded_stores_large_square_output(db_session: Session) -> None:
    """Katrori i 98745 tejkalon INTEGER 32-bit; output duhet të ruhet si BIGINT."""
    repository = JobRepository(db_session)
    job = repository.create_job(numbers=[98745], operation="square")
    db_session.commit()
    tasks = repository.list_tasks_for_job_ordered(job.job_id)
    large = 98745**2
    repository.mark_task_succeeded(task_db_id=tasks[0].id, output=large)
    db_session.commit()
    refreshed = repository.get_job_with_tasks(job.job_id)
    assert refreshed is not None
    assert refreshed.tasks[0].output == large
