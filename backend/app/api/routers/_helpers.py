from typing import Any, TypeVar

from fastapi import HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentVisibility

ModelT = TypeVar("ModelT")


def get_or_404(db: Session, model: type[ModelT], obj_id: int, resource_name: str) -> ModelT:
    """Fetch an ORM row by primary key or raise HTTP 404."""
    instance = db.get(model, obj_id)
    if instance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource_name} with id {obj_id} not found",
        )
    return instance


def extract_updates(payload: BaseModel, non_nullable: set[str] | None = None) -> dict[str, Any]:
    """Dump set fields from a PATCH payload and reject explicit nulls on non-nullable fields."""
    updates = payload.model_dump(exclude_unset=True)
    if non_nullable:
        null_fields = sorted(
            field for field in non_nullable if field in updates and updates[field] is None
        )
        if null_fields:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Fields cannot be null: {', '.join(null_fields)}",
            )
    return updates


def apply_updates(instance: Any, updates: dict[str, Any]) -> None:
    """Apply validated partial updates to an ORM model instance."""
    for field, value in updates.items():
        setattr(instance, field, value)


def commit_or_handle_error(
    db: Session,
    duplicate_detail: str = "A record with the same unique value already exists",
    fk_detail: str = "Operation blocked by referenced or dependent records",
) -> None:
    """Commit the current transaction or roll back and map IntegrityError by SQLSTATE."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        sqlstate = getattr(exc.orig, "sqlstate", None)
        if sqlstate == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=duplicate_detail,
            )
        if sqlstate == "23503":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=fk_detail,
            )
        if sqlstate in {"23514", "23502", "22001"}:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Database constraint validation failed",
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database integrity error",
        )


def delete_or_404(
    db: Session,
    model: type[ModelT],
    obj_id: int,
    resource_name: str,
    fk_detail: str = "Cannot delete record because dependent records still exist",
) -> Response:
    """Delete an ORM row safely, mapping foreign-key/check violations cleanly."""
    instance = get_or_404(db, model, obj_id, resource_name)
    db.delete(instance)
    commit_or_handle_error(db, fk_detail=fk_detail)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def ensure_no_shared_documents(
    db: Session,
    *,
    lecture_id: int,
    detail: str,
) -> None:
    """Raise HTTP 409 if any shared documents are attached to the target lecture."""
    stmt = select(Document.id).where(
        Document.visibility == DocumentVisibility.SHARED.value,
        Document.lecture_id == lecture_id,
    )
    if db.scalar(stmt.limit(1)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
        )
