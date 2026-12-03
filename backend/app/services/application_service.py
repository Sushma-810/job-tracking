import math

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Application, User
from app.schemas.application import ApplicationBase

SORT_COLUMNS = {
    "application_date": Application.application_date,
    "created_at": Application.created_at,
    "company_name": Application.company_name,
}


def get_owned_application(db: Session, user: User, application_id: int) -> Application:
    """Every lookup filters by user_id, so one user can never reach another user's data (no IDOR).
    A missing and a foreign record both return 404 so existence is not leaked."""
    app = db.scalar(
        select(Application).where(Application.id == application_id, Application.user_id == user.id)
    )
    if app is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
    return app


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def list_applications(
    db: Session, user: User, *, page, page_size, search, status_filter, location, sort_by, sort_order
) -> dict:
    stmt = select(Application).where(Application.user_id == user.id)
    if search:
        like = f"%{_escape_like(search)}%"
        stmt = stmt.where(
            Application.company_name.ilike(like, escape="\\") | Application.job_title.ilike(like, escape="\\")
        )
    if status_filter:
        stmt = stmt.where(Application.status == status_filter)
    if location:
        stmt = stmt.where(Application.location.ilike(f"%{_escape_like(location)}%", escape="\\"))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    column = SORT_COLUMNS[sort_by]
    order = column.asc() if sort_order == "asc" else column.desc()
    items = db.scalars(
        stmt.order_by(order, Application.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max(1, math.ceil(total / page_size)),
    }


def create_application(db: Session, user: User, data: ApplicationBase) -> Application:
    app = Application(user_id=user.id, **data.model_dump())
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def update_application(db: Session, user: User, application_id: int, data: ApplicationBase) -> Application:
    app = get_owned_application(db, user, application_id)
    for key, value in data.model_dump().items():
        setattr(app, key, value)
    db.commit()
    db.refresh(app)
    return app


def delete_application(db: Session, user: User, application_id: int) -> None:
    app = get_owned_application(db, user, application_id)
    db.delete(app)  # ORM cascade removes its interviews
    db.commit()
