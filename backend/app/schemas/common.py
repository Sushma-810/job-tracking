from typing import Annotated, Any
from urllib.parse import urlparse

from pydantic import BeforeValidator


def empty_to_none(v: Any) -> Any:
    """Trim strings; turn blank strings into None."""
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


def check_http_url(v: str | None) -> str | None:
    if v is None:
        return v
    parsed = urlparse(v)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Must be a valid http:// or https:// URL")
    return v


OptionalText = Annotated[str | None, BeforeValidator(empty_to_none)]
