from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import InterviewResult, InterviewType
from app.schemas.common import OptionalText, check_http_url


class InterviewBase(BaseModel):
    model_config = ConfigDict(use_enum_values=True, validate_default=True)

    interview_date: datetime
    interview_type: InterviewType
    interviewer: OptionalText = Field(default=None, max_length=150)
    meeting_link: OptionalText = Field(default=None, max_length=2048)
    notes: OptionalText = Field(default=None, max_length=2000)
    result: InterviewResult = InterviewResult.PENDING

    @field_validator("interview_date")
    @classmethod
    def to_utc(cls, v: datetime) -> datetime:
        # Naive values are treated as UTC; aware values are converted to UTC.
        return v.replace(tzinfo=timezone.utc) if v.tzinfo is None else v.astimezone(timezone.utc)

    @field_validator("meeting_link")
    @classmethod
    def valid_url(cls, v: str | None) -> str | None:
        return check_http_url(v)


class InterviewCreate(InterviewBase):
    pass


class InterviewUpdate(InterviewBase):
    pass


class InterviewOut(InterviewBase):
    model_config = ConfigDict(use_enum_values=True, from_attributes=True)

    id: int
    application_id: int
    created_at: datetime
    updated_at: datetime
