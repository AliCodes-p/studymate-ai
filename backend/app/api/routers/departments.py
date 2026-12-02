from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import or_, select

from app.api.deps import DbSession
from app.api.routers._helpers import (
    apply_updates,
    commit_or_handle_error,
    delete_or_404,
    extract_updates,
    get_or_404,
)
from app.models.department import Department
from app.models.subject import Subject
from app.schemas.department import DepartmentCreate, DepartmentResponse, DepartmentUpdate

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_department(payload: DepartmentCreate, db: DbSession) -> Department:
    existing = db.scalar(
        select(Department).where(
            or_(Department.name == payload.name, Department.code == payload.code)
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department with this name or code already exists",
        )

    department = Department(
        name=payload.name,
        code=payload.code,
        description=payload.description,
    )
    db.add(department)
    commit_or_handle_error(db, duplicate_detail="Department with this name or code already exists")
    db.refresh(department)
    return department


@router.get("", response_model=list[DepartmentResponse])
@router.get("/", response_model=list[DepartmentResponse], include_in_schema=False)
def list_departments(
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[Department]:
    stmt = select(Department).order_by(Department.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department(department_id: int, db: DbSession) -> Department:
    return get_or_404(db, Department, department_id, "Department")


@router.patch("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    payload: DepartmentUpdate,
    db: DbSession,
) -> Department:
    department = get_or_404(db, Department, department_id, "Department")
    updates = extract_updates(payload, non_nullable={"name", "code"})
    apply_updates(department, updates)
    commit_or_handle_error(db, duplicate_detail="Department with this name or code already exists")
    db.refresh(department)
    return department


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(department_id: int, db: DbSession) -> Response:
    get_or_404(db, Department, department_id, "Department")
    has_subjects = db.scalar(
        select(Subject.id).where(Subject.department_id == department_id).limit(1)
    )
    if has_subjects is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete department while subjects still exist",
        )
    return delete_or_404(
        db,
        Department,
        department_id,
        "Department",
        fk_detail="Cannot delete department while subjects still exist",
    )
