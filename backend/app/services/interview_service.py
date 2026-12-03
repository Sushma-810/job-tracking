from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Application, Interview, User
from app.schemas.interview import InterviewBase
from app.services.application_service import get_owned_application


def _owned_interview(db: Session, user: User, interview_id: int, application_id: int | None = None) -> Interview:
    stmt = (
        select(Interview)
        .join(Application, Interview.application_id == Application.id)
        .where(Interview.id == interview_id, Application.user_id == user.id)
    )
    if application_id is not None:
        stmt = stmt.where(Interview.application_id == application_id)
    interview = db.scalar(stmt)
    if interview is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Interview not found")
    return interview


def list_interviews(db: Session, user: User, application_id: int) -> list[Interview]:
    get_owned_application(db, user, application_id)
    return list(
        db.scalars(
            select(Interview).where(Interview.application_id == application_id).order_by(Interview.interview_date)
        )
    )


def create_interview(db: Session, user: User, application_id: int, data: InterviewBase) -> Interview:
    get_owned_application(db, user, application_id)
    interview = Interview(application_id=application_id, **data.model_dump())
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview


def update_interview(
    db: Session, user: User, interview_id: int, data: InterviewBase, application_id: int | None = None
) -> Interview:
    interview = _owned_interview(db, user, interview_id, application_id)
    for key, value in data.model_dump().items():
        setattr(interview, key, value)
    db.commit()
    db.refresh(interview)
    return interview


def delete_interview(db: Session, user: User, interview_id: int, application_id: int | None = None) -> None:
    interview = _owned_interview(db, user, interview_id, application_id)
    db.delete(interview)
    db.commit()
