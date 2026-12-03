from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.models.enums import ApplicationStatus, JobType
from app.schemas.common import OptionalText, check_http_url

Required150 = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


class ApplicationBase(BaseModel):
    model_config = ConfigDict(use_enum_values=True, validate_default=True)

    company_name: Required150
    job_title: Required150
    location: OptionalText = Field(default=None, max_length=150)
    job_type: JobType | None = None
    job_url: OptionalText = Field(default=None, max_length=2048)
    application_date: date
    salary_range: OptionalText = Field(default=None, max_length=80)
    status: ApplicationStatus = ApplicationStatus.SAVED
    notes: OptionalText = Field(default=None, max_length=2000)

    @field_validator("job_url")
    @classmethod
    def valid_url(cls, v: str | None) -> str | None:
        return check_http_url(v)


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(ApplicationBase):
    """PUT replaces all editable fields."""


class ApplicationOut(ApplicationBase):
    model_config = ConfigDict(use_enum_values=True, from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ApplicationPage(BaseModel):
    items: list[ApplicationOut]
    total: int
    page: int
    page_size: int
    total_pages: int
