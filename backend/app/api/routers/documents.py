from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select

from app.api.deps import DbSession
from app.api.routers._helpers import (
    apply_updates,
    commit_or_handle_error,
    delete_or_404,
    extract_updates,
    get_or_404,
)
from app.core.storage import build_server_file_path
from app.models.document import Document, DocumentVisibility
from app.models.lecture import Lecture
from app.models.user import User
from app.schemas.document import DocumentCreate, DocumentResponse, DocumentUpdate

router = APIRouter(prefix="/documents", tags=["Documents"])


def _validate_document_relations(
    db: DbSession,
    visibility: str,
    lecture_id: int | None,
    owner_id: int | None,
) -> None:
    """Enforce shared/private invariants and verify referenced lecture and owner exist."""
    if visibility == DocumentVisibility.SHARED.value:
        if lecture_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Shared documents must be linked to a lecture (lecture_id is required)",
            )
        if owner_id is not None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Shared documents must not be assigned an owner (owner_id must be null)",
            )
    if visibility == DocumentVisibility.PRIVATE.value and owner_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Private documents must belong to an owner (owner_id is required)",
        )
    if lecture_id is not None:
        get_or_404(db, Lecture, lecture_id, "Lecture")
    if owner_id is not None:
        get_or_404(db, User, owner_id, "User")


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_document(payload: DocumentCreate, db: DbSession) -> Document:
    # TODO(auth): Once JWT authentication is wired in, derive owner_id for private uploads
    # from the authenticated user and restrict shared uploads to admin/curator roles.
    visibility_value = payload.visibility.value
    _validate_document_relations(db, visibility_value, payload.lecture_id, payload.owner_id)

    server_file_path = build_server_file_path(
        visibility=payload.visibility,
        file_name=payload.file_name,
        lecture_id=payload.lecture_id,
        owner_id=payload.owner_id,
    )

    document = Document(
        title=payload.title,
        file_name=payload.file_name,
        file_path=server_file_path,
        mime_type=payload.mime_type,
        file_size_bytes=payload.file_size_bytes,
        page_count=payload.page_count,
        visibility=visibility_value,
        lecture_id=payload.lecture_id,
        owner_id=payload.owner_id,
    )
    db.add(document)
    commit_or_handle_error(db, duplicate_detail="Document storage path already exists")
    db.refresh(document)
    return document


@router.get("", response_model=list[DocumentResponse])
@router.get("/", response_model=list[DocumentResponse], include_in_schema=False)
def list_documents(
    db: DbSession,
    visibility: DocumentVisibility | None = Query(default=None),
    lecture_id: int | None = Query(default=None, gt=0),
    owner_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[Document]:
    # TODO(auth): Enforce isolation so students only see shared documents plus their own private documents.
    stmt = select(Document)
    if visibility is not None:
        stmt = stmt.where(Document.visibility == visibility.value)
    if lecture_id is not None:
        stmt = stmt.where(Document.lecture_id == lecture_id)
    if owner_id is not None:
        stmt = stmt.where(Document.owner_id == owner_id)

    stmt = stmt.order_by(Document.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: DbSession) -> Document:
    # TODO(auth): Check deps.can_access_document(document, current_user.id) before returning private docs.
    return get_or_404(db, Document, document_id, "Document")


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, payload: DocumentUpdate, db: DbSession) -> Document:
    # TODO(auth): Check deps.can_modify_private_document or admin role before modifying.
    document = get_or_404(db, Document, document_id, "Document")
    updates = extract_updates(
        payload,
        non_nullable={"title", "mime_type"},
    )

    apply_updates(document, updates)
    commit_or_handle_error(db)
    db.refresh(document)
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: DbSession) -> Response:
    # TODO(auth): Check deps.can_modify_private_document or admin role before deleting.
    return delete_or_404(db, Document, document_id, "Document")
