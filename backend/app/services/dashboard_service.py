from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Application, Interview, User
from app.models.enums import ApplicationStatus


def get_stats(db: Session, user: User) -> dict:
    by_status = {s.value: 0 for s in ApplicationStatus}
    rows = db.execute(
        select(Application.status, func.count()).where(Application.user_id == user.id).group_by(Application.status)
    ).all()
    for status_value, count in rows:
        by_status[status_value] = count

    recent = db.scalars(
        select(Application)
        .where(Application.user_id == user.id)
        .order_by(Application.created_at.desc(), Application.id.desc())
        .limit(5)
    ).all()

    upcoming_rows = db.execute(
        select(Interview, Application.company_name, Application.job_title)
        .join(Application, Interview.application_id == Application.id)
        .where(Application.user_id == user.id, Interview.interview_date >= datetime.now(timezone.utc))
        .order_by(Interview.interview_date.asc())
        .limit(5)
    ).all()
    upcoming = [
        {
            "id": i.id,
            "application_id": i.application_id,
            "company_name": company,
            "job_title": title,
            "interview_date": i.interview_date,
            "interview_type": i.interview_type,
            "interviewer": i.interviewer,
            "meeting_link": i.meeting_link,
            "result": i.result,
        }
        for i, company, title in upcoming_rows
    ]
    return {
        "total_applications": sum(by_status.values()),
        "by_status": by_status,
        "recent_applications": recent,
        "upcoming_interviews": upcoming,
    }
