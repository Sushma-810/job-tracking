from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.models.enums import ApplicationStatus
from app.schemas.application import ApplicationCreate, ApplicationOut, ApplicationPage, ApplicationUpdate
from app.services import application_service as svc

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.get("", response_model=ApplicationPage)
def list_applications(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: str | None = Query(None, max_length=100, description="Matches company name or job title"),
    status_filter: ApplicationStatus | None = Query(None, alias="status"),
    location: str | None = Query(None, max_length=150),
    sort_by: Literal["application_date", "created_at", "company_name"] = "application_date",
    sort_order: Literal["asc", "desc"] = "desc",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return svc.list_applications(
        db,
        user,
        page=page,
        page_size=page_size,
        search=search.strip() if search else None,
        status_filter=status_filter.value if status_filter else None,
        location=location.strip() if location else None,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.post("", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(data: ApplicationCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.create_application(db, user, data)


@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.get_owned_application(db, user, application_id)


@router.put("/{application_id}", response_model=ApplicationOut)
def update_application(
    application_id: int, data: ApplicationUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return svc.update_application(db, user, application_id, data)


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    svc.delete_application(db, user, application_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
