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
from app.models.department import Department
from app.models.lecture import Lecture
from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.post("", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_subject(payload: SubjectCreate, db: DbSession) -> Subject:
    get_or_404(db, Department, payload.department_id, "Department")

    existing = db.scalar(
        select(Subject).where(
            Subject.department_id == payload.department_id,
            Subject.code == payload.code,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Subject code already exists in this department",
        )

    subject = Subject(
        department_id=payload.department_id,
        name=payload.name,
        code=payload.code,
        description=payload.description,
    )
    db.add(subject)
    commit_or_handle_error(db, duplicate_detail="Subject code already exists in this department")
    db.refresh(subject)
    return subject


@router.get("", response_model=list[SubjectResponse])
@router.get("/", response_model=list[SubjectResponse], include_in_schema=False)
def list_subjects(
    db: DbSession,
    department_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[Subject]:
    stmt = select(Subject)
    if department_id is not None:
        stmt = stmt.where(Subject.department_id == department_id)
    stmt = stmt.order_by(Subject.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(subject_id: int, db: DbSession) -> Subject:
    return get_or_404(db, Subject, subject_id, "Subject")


@router.patch("/{subject_id}", response_model=SubjectResponse)
def update_subject(subject_id: int, payload: SubjectUpdate, db: DbSession) -> Subject:
    subject = get_or_404(db, Subject, subject_id, "Subject")
    updates = extract_updates(payload, non_nullable={"department_id", "name", "code"})

    if "department_id" in updates:
        get_or_404(db, Department, updates["department_id"], "Department")

    apply_updates(subject, updates)
    commit_or_handle_error(db, duplicate_detail="Subject code already exists in this department")
    db.refresh(subject)
    return subject


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, db: DbSession) -> Response:
    get_or_404(db, Subject, subject_id, "Subject")
    has_lectures = db.scalar(
        select(Lecture.id).where(Lecture.subject_id == subject_id).limit(1)
    )
    if has_lectures is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete subject while lectures still exist",
        )
    return delete_or_404(
        db,
        Subject,
        subject_id,
        "Subject",
        fk_detail="Cannot delete subject while lectures still exist",
    )
