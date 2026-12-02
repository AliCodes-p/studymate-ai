"""add user role and harden document constraints

Revision ID: e6497c965453
Revises: 1c8526c4ffe8
Create Date: 2026-12-02 21:49:27.521815

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e6497c965453'
down_revision: Union[str, Sequence[str], None] = '1c8526c4ffe8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint("uq_documents_file_path", "documents", ["file_path"])
    op.drop_constraint(op.f("documents_lecture_id_fkey"), "documents", type_="foreignkey")
    op.create_foreign_key(
        "documents_lecture_id_fkey",
        "documents",
        "lectures",
        ["lecture_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.drop_constraint(
        "ck_documents_visibility_ownership_integrity",
        "documents",
        type_="check",
    )
    op.create_check_constraint(
        "ck_documents_visibility_ownership_integrity",
        "documents",
        "(visibility = 'shared' AND lecture_id IS NOT NULL AND owner_id IS NULL) OR "
        "(visibility = 'private' AND owner_id IS NOT NULL)",
    )

    op.add_column(
        "users",
        sa.Column("role", sa.String(length=20), server_default="student", nullable=False),
    )
    op.create_index(op.f("ix_users_role"), "users", ["role"], unique=False)
    op.create_check_constraint(
        "ck_users_role_valid",
        "users",
        "role IN ('student', 'admin')",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_users_role_valid", "users", type_="check")
    op.drop_index(op.f("ix_users_role"), table_name="users")
    op.drop_column("users", "role")

    op.drop_constraint(
        "ck_documents_visibility_ownership_integrity",
        "documents",
        type_="check",
    )
    op.create_check_constraint(
        "ck_documents_visibility_ownership_integrity",
        "documents",
        "(visibility = 'shared' AND lecture_id IS NOT NULL) OR "
        "(visibility = 'private' AND owner_id IS NOT NULL)",
    )
    op.drop_constraint("documents_lecture_id_fkey", "documents", type_="foreignkey")
    op.create_foreign_key(
        op.f("documents_lecture_id_fkey"),
        "documents",
        "lectures",
        ["lecture_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.drop_constraint("uq_documents_file_path", "documents", type_="unique")
