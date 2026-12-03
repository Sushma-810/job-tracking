from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.resume import ResumeOut
from app.services import resume_service as svc
from app.services.storage import get_storage

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.save_resume(db, user, file)


@router.get("", response_model=list[ResumeOut])
def list_resumes(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return svc.list_resumes(db, user)


@router.get("/{resume_id}", summary="Download a resume file")
def download_resume(resume_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    resume = svc.get_owned_resume(db, user, resume_id)
    response = get_storage().download_response(resume.storage_key, resume.filename, resume.content_type)
    if response is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "File not found")
    return response


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(resume_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    svc.delete_resume(db, user, resume_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
