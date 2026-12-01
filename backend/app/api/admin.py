from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.dependencies import get_current_user
from app.models.university import University


router = APIRouter(
    prefix="/admin",
    tags=["Platform Admin"]
)


class UniversityApproval(BaseModel):
    rejection_reason: str | None = None


def require_platform_admin(current_user: dict):
    if current_user["role"] != "platform_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only platform admins can perform this action."
        )


@router.get("/universities/pending")
def get_pending_universities(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_platform_admin(current_user)

    universities = db.query(University).filter(
        University.approval_status == "pending"
    ).all()

    return [
        {
            "id": university.id,
            "name": university.name,
            "location": university.location,
            "website": university.website,
            "approval_status": university.approval_status,
            "submitted_by": university.submitted_by,
        }
        for university in universities
    ]


@router.put("/universities/{university_id}/approve")
def approve_university(
    university_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_platform_admin(current_user)

    university = db.query(University).filter(
        University.id == university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    if university.approval_status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending universities can be approved."
        )

    university.approval_status = "approved"
    university.reviewed_by = current_user["user_id"]
    university.rejection_reason = None

    db.commit()
    db.refresh(university)

    return {
        "message": "University approved successfully.",
        "university": {
            "id": university.id,
            "name": university.name,
            "approval_status": university.approval_status,
            "reviewed_by": university.reviewed_by,
        }
    }


@router.put("/universities/{university_id}/reject")
def reject_university(
    university_id: int,
    approval_data: UniversityApproval,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_platform_admin(current_user)

    university = db.query(University).filter(
        University.id == university_id
    ).first()

    if not university:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="University not found."
        )

    if university.approval_status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending universities can be rejected."
        )

    university.approval_status = "rejected"
    university.reviewed_by = current_user["user_id"]
    university.rejection_reason = approval_data.rejection_reason

    db.commit()
    db.refresh(university)

    return {
        "message": "University rejected.",
        "university": {
            "id": university.id,
            "name": university.name,
            "approval_status": university.approval_status,
            "rejection_reason": university.rejection_reason,
            "reviewed_by": university.reviewed_by,
        }
    }
