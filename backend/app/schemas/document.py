from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.storage import sanitize_pdf_filename
from app.models.document import DocumentVisibility
from app.schemas._validators import clean_required_text


def _validate_pdf_mime_type(value: str) -> str:
    cleaned = clean_required_text(value, "mime_type").lower()
    if cleaned != "application/pdf":
        raise ValueError("Only application/pdf documents are supported")
    return cleaned


class DocumentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    file_name: str = Field(..., min_length=1, max_length=255)
    mime_type: str = Field(default="application/pdf", min_length=1, max_length=100)
    file_size_bytes: int | None = Field(default=None, ge=0)
    page_count: int | None = Field(default=None, ge=0)
    visibility: DocumentVisibility = DocumentVisibility.PRIVATE
    lecture_id: int | None = Field(default=None, gt=0)
    owner_id: int | None = Field(default=None, gt=0)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        return clean_required_text(value, "title")

    @field_validator("file_name")
    @classmethod
    def normalize_file_name(cls, value: str) -> str:
        return sanitize_pdf_filename(value)

    @field_validator("mime_type")
    @classmethod
    def normalize_mime_type(cls, value: str) -> str:
        return _validate_pdf_mime_type(value)


class DocumentCreate(DocumentBase):
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_visibility_links(self) -> "DocumentCreate":
        if self.visibility == DocumentVisibility.SHARED:
            if self.lecture_id is None:
                raise ValueError("Shared documents must be linked to a lecture (lecture_id is required)")
            if self.owner_id is not None:
                raise ValueError("Shared documents must not be assigned an owner (owner_id must be null)")
        if self.visibility == DocumentVisibility.PRIVATE and self.owner_id is None:
            raise ValueError("Private documents must belong to an owner (owner_id is required)")
        return self


class DocumentUpdate(BaseModel):
    """Mutable non-storage document metadata fields (scope/path fields are immutable after creation)."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=255)
    mime_type: str | None = Field(default=None, min_length=1, max_length=100)
    file_size_bytes: int | None = Field(default=None, ge=0)
    page_count: int | None = Field(default=None, ge=0)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return clean_required_text(value, "title")

    @field_validator("mime_type")
    @classmethod
    def normalize_mime_type(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_pdf_mime_type(value)


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    file_name: str
    file_path: str
    mime_type: str
    file_size_bytes: int | None
    page_count: int | None
    visibility: DocumentVisibility
    lecture_id: int | None
    owner_id: int | None
    created_at: datetime
    updated_at: datetime
