from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.interview import InterviewCreate, InterviewOut, InterviewUpdate
from app.services import interview_service as svc

router = APIRouter(prefix="/api", tags=["interviews"])


@router.post("/applications/{application_id}/interviews", response_model=InterviewOut, status_code=status.HTTP_201_CREATED)
def create_interview(
    application_id: int, data: InterviewCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return svc.create_interview(db, user, application_id, data)


@router.get("/applications/{application_id}/interviews", response_model=list[InterviewOut])
def list_interviews(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.list_interviews(db, user, application_id)


@router.put("/applications/{application_id}/interviews/{interview_id}", response_model=InterviewOut)
def update_interview(
    application_id: int,
    interview_id: int,
    data: InterviewUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return svc.update_interview(db, user, interview_id, data, application_id)


@router.delete("/applications/{application_id}/interviews/{interview_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_interview(
    application_id: int, interview_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    svc.delete_interview(db, user, interview_id, application_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Shorter routes used by the JobTrack frontend (it only knows the interview id).
@router.put("/interviews/{interview_id}", response_model=InterviewOut, include_in_schema=True)
def update_interview_by_id(
    interview_id: int, data: InterviewUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return svc.update_interview(db, user, interview_id, data)


@router.delete("/interviews/{interview_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_interview_by_id(interview_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    svc.delete_interview(db, user, interview_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
