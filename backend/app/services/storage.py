"""File storage abstraction.

Routers and services only talk to `StorageBackend`. To add AWS S3 later, write an `S3Storage`
class implementing the same three methods (using boto3, with download_response returning a
redirect to a presigned URL) and return it from `get_storage()` when STORAGE_BACKEND=s3.
"""
from abc import ABC, abstractmethod
from functools import lru_cache
from pathlib import Path

from fastapi.responses import FileResponse, Response

from app.config import get_settings


class StorageBackend(ABC):
    name: str

    @abstractmethod
    def save(self, key: str, data: bytes) -> None: ...

    @abstractmethod
    def delete(self, key: str) -> None: ...

    @abstractmethod
    def download_response(self, key: str, filename: str, content_type: str) -> Response | None:
        """Return a response that serves the file, or None if it does not exist."""


class LocalStorage(StorageBackend):
    name = "local"

    def __init__(self, base_dir: str):
        self.base = Path(base_dir).resolve()

    def _path(self, key: str) -> Path:
        path = (self.base / key).resolve()
        if not path.is_relative_to(self.base):  # path traversal guard
            raise ValueError("Invalid storage key")
        return path

    def save(self, key: str, data: bytes) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)

    def download_response(self, key: str, filename: str, content_type: str) -> Response | None:
        path = self._path(key)
        if not path.is_file():
            return None
        return FileResponse(path, media_type=content_type, filename=filename)


@lru_cache
def get_storage() -> StorageBackend:
    settings = get_settings()
    if settings.storage_backend == "local":
        return LocalStorage(settings.upload_dir)
    raise RuntimeError(f"Unsupported STORAGE_BACKEND: {settings.storage_backend}")
