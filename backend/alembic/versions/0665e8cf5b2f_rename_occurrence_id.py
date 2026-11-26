"""rename occurrence id

Revision ID: 0665e8cf5b2f
Revises: a7d04c89f50b
Create Date: 2026-11-25 15:18:04.930684

"""

from typing import Sequence, Union  # noqa: UP035

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0665e8cf5b2f"
down_revision: Union[str, Sequence[str], None] = "a7d04c89f50b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "task_occurrences",
        "id",
        new_column_name="occurrence_id",
    )
    # pass


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "task_occurrences",
        "id",
        new_column_name="occurrence_id",
    )
    # pass
