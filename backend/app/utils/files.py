import io
import os
import re
import zipfile

ALLOWED_EXTENSIONS = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._ \-()]")


def sanitize_filename(name: str | None) -> str:
    """Display-name only. Strips any directory part and unsafe characters."""
    name = (name or "").replace("\\", "/")
    name = os.path.basename(name).strip().lstrip(".")
    name = _SAFE_CHARS.sub("_", name)[:200].strip()
    return name or "resume"


def get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def content_matches_extension(data: bytes, ext: str) -> bool:
    """Check the real file signature, not just the name the client sent."""
    if ext == "pdf":
        return data.startswith(b"%PDF-")
    if ext == "docx":
        if not data.startswith(b"PK\x03\x04"):
            return False
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                names = zf.namelist()
        except zipfile.BadZipFile:
            return False
        return "[Content_Types].xml" in names and any(n.startswith("word/") for n in names)
    return False
