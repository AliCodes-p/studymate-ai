"""restrict department and subject deletion cascades

Revision ID: e4a865acdfa9
Revises: e6497c965453
Create Date: 2026-12-02 22:06:16.685989

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e4a865acdfa9'
down_revision: Union[str, Sequence[str], None] = 'e6497c965453'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(op.f("lectures_subject_id_fkey"), "lectures", type_="foreignkey")
    op.create_foreign_key(
        "lectures_subject_id_fkey",
        "lectures",
        "subjects",
        ["subject_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.drop_constraint(op.f("subjects_department_id_fkey"), "subjects", type_="foreignkey")
    op.create_foreign_key(
        "subjects_department_id_fkey",
        "subjects",
        "departments",
        ["department_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("subjects_department_id_fkey", "subjects", type_="foreignkey")
    op.create_foreign_key(
        op.f("subjects_department_id_fkey"),
        "subjects",
        "departments",
        ["department_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_constraint("lectures_subject_id_fkey", "lectures", type_="foreignkey")
    op.create_foreign_key(
        op.f("lectures_subject_id_fkey"),
        "lectures",
        "subjects",
        ["subject_id"],
        ["id"],
        ondelete="CASCADE",
    )
