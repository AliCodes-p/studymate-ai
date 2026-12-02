from fastapi import APIRouter

from app.api.routers import departments, documents, lectures, subjects, users

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(users.router)
api_router.include_router(departments.router)
api_router.include_router(subjects.router)
api_router.include_router(lectures.router)
api_router.include_router(documents.router)
