from sqlalchemy import create_engine
from app.core.config import settings
from app.db.base import Base
import app.models  # noqa: F401 - register all ORM models with Base.metadata

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
)