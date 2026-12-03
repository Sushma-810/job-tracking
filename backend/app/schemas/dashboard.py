from datetime import datetime

from pydantic import BaseModel

from app.schemas.application import ApplicationOut


class UpcomingInterview(BaseModel):
    id: int
    application_id: int
    company_name: str
    job_title: str
    interview_date: datetime
    interview_type: str
    interviewer: str | None = None
    meeting_link: str | None = None
    result: str


class DashboardStats(BaseModel):
    total_applications: int
    by_status: dict[str, int]
    recent_applications: list[ApplicationOut]
    upcoming_interviews: list[UpcomingInterview]
