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
from app.core.security import hash_password
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_user(payload: UserCreate, db: DbSession) -> User:
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=UserRole.STUDENT.value,
        is_active=True,
    )
    db.add(user)
    commit_or_handle_error(db, duplicate_detail="A user with this email already exists")
    db.refresh(user)
    return user


@router.get("", response_model=list[UserResponse])
@router.get("/", response_model=list[UserResponse], include_in_schema=False)
def list_users(
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[User]:
    # TODO(auth): Restrict user listing to authenticated admin/authorized scopes once auth is enabled.
    stmt = select(User).order_by(User.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: DbSession) -> User:
    return get_or_404(db, User, user_id, "User")


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, payload: UserUpdate, db: DbSession) -> User:
    user = get_or_404(db, User, user_id, "User")
    updates = extract_updates(payload, non_nullable={"full_name", "email", "password", "is_active"})

    if "email" in updates and updates["email"] != user.email:
        existing = db.scalar(select(User).where(User.email == updates["email"]))
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

    if "password" in updates:
        password = updates.pop("password")
        if password is not None:
            user.hashed_password = hash_password(password)

    apply_updates(user, updates)
    commit_or_handle_error(db, duplicate_detail="A user with this email already exists")
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: DbSession) -> Response:
    return delete_or_404(
        db,
        User,
        user_id,
        "User",
        fk_detail="Cannot delete user because dependent records block deletion",
    )
