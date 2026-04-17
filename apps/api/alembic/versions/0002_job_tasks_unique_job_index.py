"""unique job_id+index on job_tasks

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-15

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint("uq_job_tasks_job_id_index", "job_tasks", ["job_id", "index"])


def downgrade() -> None:
    op.drop_constraint("uq_job_tasks_job_id_index", "job_tasks", type_="unique")
