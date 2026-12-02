from fastapi import APIRouter, Query, Response, status
from sqlalchemy import select

from app.api.deps import DbSession
from app.api.routers._helpers import (
    apply_updates,
    commit_or_handle_error,
    delete_or_404,
    ensure_no_shared_documents,
    extract_updates,
    get_or_404,
)
from app.models.lecture import Lecture
from app.models.subject import Subject
from app.schemas.lecture import LectureCreate, LectureResponse, LectureUpdate

router = APIRouter(prefix="/lectures", tags=["Lectures"])


@router.post("", response_model=LectureResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=LectureResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_lecture(payload: LectureCreate, db: DbSession) -> Lecture:
    get_or_404(db, Subject, payload.subject_id, "Subject")

    lecture = Lecture(
        subject_id=payload.subject_id,
        title=payload.title,
        topic=payload.topic,
        description=payload.description,
        order_index=payload.order_index,
    )
    db.add(lecture)
    commit_or_handle_error(db)
    db.refresh(lecture)
    return lecture


@router.get("", response_model=list[LectureResponse])
@router.get("/", response_model=list[LectureResponse], include_in_schema=False)
def list_lectures(
    db: DbSession,
    subject_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[Lecture]:
    stmt = select(Lecture)
    if subject_id is not None:
        stmt = stmt.where(Lecture.subject_id == subject_id)
    stmt = stmt.order_by(Lecture.order_index, Lecture.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/{lecture_id}", response_model=LectureResponse)
def get_lecture(lecture_id: int, db: DbSession) -> Lecture:
    return get_or_404(db, Lecture, lecture_id, "Lecture")


@router.patch("/{lecture_id}", response_model=LectureResponse)
def update_lecture(lecture_id: int, payload: LectureUpdate, db: DbSession) -> Lecture:
    lecture = get_or_404(db, Lecture, lecture_id, "Lecture")
    updates = extract_updates(payload, non_nullable={"subject_id", "title", "order_index"})

    if "subject_id" in updates:
        get_or_404(db, Subject, updates["subject_id"], "Subject")

    apply_updates(lecture, updates)
    commit_or_handle_error(db)
    db.refresh(lecture)
    return lecture


@router.delete("/{lecture_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lecture(lecture_id: int, db: DbSession) -> Response:
    get_or_404(db, Lecture, lecture_id, "Lecture")
    ensure_no_shared_documents(
        db,
        lecture_id=lecture_id,
        detail="Cannot delete lecture while shared documents are still attached to it",
    )
    return delete_or_404(
        db,
        Lecture,
        lecture_id,
        "Lecture",
        fk_detail="Cannot delete lecture while shared documents are still attached to it",
    )
