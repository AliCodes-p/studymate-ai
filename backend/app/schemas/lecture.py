from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas._validators import clean_optional_text, clean_required_text


class LectureBase(BaseModel):
    subject_id: int = Field(..., gt=0)
    title: str = Field(..., min_length=1, max_length=200)
    topic: str | None = Field(default=None, max_length=200)
    description: str | None = None
    order_index: int = Field(default=0, ge=0)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        return clean_required_text(value, "title")

    @field_validator("topic")
    @classmethod
    def normalize_topic(cls, value: str | None) -> str | None:
        return clean_optional_text(value)


class LectureCreate(LectureBase):
    pass


class LectureUpdate(BaseModel):
    subject_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    topic: str | None = Field(default=None, max_length=200)
    description: str | None = None
    order_index: int | None = Field(default=None, ge=0)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return clean_required_text(value, "title")

    @field_validator("topic")
    @classmethod
    def normalize_topic(cls, value: str | None) -> str | None:
        return clean_optional_text(value)


class LectureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_id: int
    title: str
    topic: str | None
    description: str | None
    order_index: int
    created_at: datetime
    updated_at: datetime
