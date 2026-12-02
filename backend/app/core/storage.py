from pathlib import Path
import re
import uuid

from app.core.config import settings
from app.models.document import DocumentVisibility

_SAFE_FILENAME_CHARS = re.compile(r"[^A-Za-z0-9._-]+")
_MAX_FILENAME_BYTES = 255


def sanitize_pdf_filename(file_name: str) -> str:
    """Validate and sanitize a PDF filename without allowing directory components."""
    cleaned = file_name.strip()
    if "/" in cleaned or "\\" in cleaned or "\x00" in cleaned or cleaned in {".", ".."}:
        raise ValueError("file_name must not contain path separators or traversal sequences")

    safe_name = _SAFE_FILENAME_CHARS.sub("_", cleaned).strip("._")
    if not safe_name or not safe_name.lower().endswith(".pdf"):
        raise ValueError("file_name must be a valid .pdf filename")

    stem = safe_name[:-4].strip("._")
    if not stem:
        raise ValueError("file_name must include a non-empty name before .pdf")

    return f"{stem}.pdf"


def build_server_file_path(
    visibility: DocumentVisibility,
    file_name: str,
    lecture_id: int | None = None,
    owner_id: int | None = None,
) -> str:
    """Generate a server-controlled storage path for a document PDF within STORAGE_DIR."""
    if visibility == DocumentVisibility.SHARED:
        if lecture_id is None or lecture_id <= 0:
            raise ValueError("lecture_id must be a positive integer for shared documents")
        scope_dir = Path("shared") / "lectures" / str(lecture_id)
    elif visibility == DocumentVisibility.PRIVATE:
        if owner_id is None or owner_id <= 0:
            raise ValueError("owner_id must be a positive integer for private documents")
        scope_dir = Path("private") / "users" / str(owner_id)
    else:
        raise ValueError(f"Unsupported document visibility: {visibility}")

    safe_name = sanitize_pdf_filename(file_name)
    unique_prefix = f"{uuid.uuid4().hex}_"
    max_stem_len = _MAX_FILENAME_BYTES - len(unique_prefix) - len(".pdf")
    stem = safe_name[:-4][:max_stem_len].rstrip("._") or "document"
    unique_name = f"{unique_prefix}{stem}.pdf"

    storage_root = Path(settings.STORAGE_DIR.strip() or "storage/documents")
    target_path = storage_root / scope_dir / unique_name

    resolved_root = storage_root.resolve()
    resolved_target = target_path.resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise ValueError("Resolved document path escapes configured STORAGE_DIR")

    return str(target_path)
