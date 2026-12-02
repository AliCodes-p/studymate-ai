from app.schemas.department import DepartmentCreate, DepartmentResponse, DepartmentUpdate
from app.schemas.document import DocumentCreate, DocumentResponse, DocumentUpdate
from app.schemas.lecture import LectureCreate, LectureResponse, LectureUpdate
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.schemas.user import UserCreate, UserResponse, UserUpdate

__all__ = [
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "DepartmentCreate",
    "DepartmentUpdate",
    "DepartmentResponse",
    "SubjectCreate",
    "SubjectUpdate",
    "SubjectResponse",
    "LectureCreate",
    "LectureUpdate",
    "LectureResponse",
    "DocumentCreate",
    "DocumentUpdate",
    "DocumentResponse",
]
