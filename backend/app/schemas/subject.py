from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas._validators import clean_required_text


class SubjectBase(BaseModel):
    department_id: int = Field(..., gt=0)
    name: str = Field(..., min_length=1, max_length=150)
    code: str = Field(..., min_length=1, max_length=32)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return clean_required_text(value, "name")

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        return clean_required_text(value, "code", uppercase=True)


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    department_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    code: str | None = Field(default=None, min_length=1, max_length=32)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return clean_required_text(value, "name")

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return clean_required_text(value, "code", uppercase=True)


class SubjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    department_id: int
    name: str
    code: str
    description: str | None
    created_at: datetime
    updated_at: datetime
