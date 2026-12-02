from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.document import Document, DocumentVisibility
from app.models.user import User, UserRole

DbSession = Annotated[Session, Depends(get_db)]


def can_access_document(document: Document, current_user: User | None) -> bool:
    """Allow active authenticated students/admins to read shared docs, and owner-only for private docs."""
    if current_user is None or not current_user.is_active:
        return False
    if document.visibility == DocumentVisibility.SHARED.value:
        return current_user.role in {UserRole.STUDENT.value, UserRole.ADMIN.value}
    if document.visibility == DocumentVisibility.PRIVATE.value:
        return document.owner_id == current_user.id
    return False


def can_modify_private_document(document: Document, current_user: User | None) -> bool:
    """Check whether an active authenticated user owns a private document for update/delete."""
    if current_user is None or not current_user.is_active:
        return False
    return (
        document.visibility == DocumentVisibility.PRIVATE.value
        and document.owner_id == current_user.id
    )


def can_manage_shared_documents(current_user: User | None) -> bool:
    """Check whether an active authenticated user has admin privileges for shared library docs."""
    return (
        current_user is not None
        and current_user.is_active
        and current_user.role == UserRole.ADMIN.value
    )
