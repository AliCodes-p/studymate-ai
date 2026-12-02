from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.lecture import Lecture
    from app.models.user import User


class DocumentVisibility(str, Enum):
    """Distinguishes university-wide shared lecture PDFs from private student uploads."""

    SHARED = "shared"
    PRIVATE = "private"


class Document(Base):
    """PDF document metadata for both shared university materials and private student uploads."""

    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(
            "visibility IN ('shared', 'private')",
            name="ck_documents_visibility_valid",
        ),
        CheckConstraint(
            "(visibility = 'shared' AND lecture_id IS NOT NULL AND owner_id IS NULL) OR "
            "(visibility = 'private' AND owner_id IS NOT NULL)",
            name="ck_documents_visibility_ownership_integrity",
        ),
        CheckConstraint(
            "file_size_bytes IS NULL OR file_size_bytes >= 0",
            name="ck_documents_file_size_non_negative",
        ),
        CheckConstraint(
            "page_count IS NULL OR page_count >= 0",
            name="ck_documents_page_count_non_negative",
        ),
        Index("ix_documents_visibility_owner", "visibility", "owner_id"),
        Index("ix_documents_visibility_lecture", "visibility", "lecture_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500), unique=True)
    mime_type: Mapped[str] = mapped_column(String(100), default="application/pdf")
    file_size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    page_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    visibility: Mapped[str] = mapped_column(
        String(20),
        default=DocumentVisibility.PRIVATE.value,
        index=True,
    )

    lecture_id: Mapped[int | None] = mapped_column(
        ForeignKey("lectures.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    owner_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    lecture: Mapped["Lecture | None"] = relationship(back_populates="documents")
    owner: Mapped["User | None"] = relationship(back_populates="documents")
